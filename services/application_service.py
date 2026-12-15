import sqlite3
from contextlib import closing
from dataclasses import replace

from database import DB_PATH, get_connection
from models import JobApplication, Status


class ApplicationNotFoundError(Exception):
    pass


class DuplicateApplicationError(Exception):
    pass


class ApplicationService:
    UPDATABLE_FIELDS = {
        "company", "role", "application_date",
        "status", "priority", "job_url", "notes",
    }

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    # ---------- Create ----------
    def add_application(self, app: JobApplication) -> JobApplication:
        sql = """
            INSERT INTO applications
                (company, role, application_date, status, priority, job_url, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (app.company, app.role, app.application_date,
                  app.status.value, app.priority, app.job_url, app.notes)
        try:
            with closing(get_connection(self.db_path)) as conn:
                with conn:  # commits on success, rolls back on exception
                    cursor = conn.execute(sql, params)
        except sqlite3.IntegrityError as exc:
            raise self._translate_integrity_error(exc, app) from exc
        app.id = cursor.lastrowid
        return app

    # ---------- Read ----------
    def get_application(self, app_id: int) -> JobApplication:
        with closing(get_connection(self.db_path)) as conn:
            row = conn.execute(
                "SELECT * FROM applications WHERE id = ?", (app_id,)
            ).fetchone()
        if row is None:
            raise ApplicationNotFoundError(f"No application with id {app_id}")
        return self._row_to_application(row)

    def get_all_applications(self) -> list[JobApplication]:
        with closing(get_connection(self.db_path)) as conn:
            rows = conn.execute("SELECT * FROM applications ORDER BY id").fetchall()
        return [self._row_to_application(row) for row in rows]

    # ---------- Update ----------
    def update_application(self, app_id: int, **changes) -> JobApplication:
        unknown = set(changes) - self.UPDATABLE_FIELDS
        if unknown:
            raise ValueError(f"Cannot update unknown field(s): {sorted(unknown)}")

        current = self.get_application(app_id)
        # replace() builds a new object, so __post_init__ re-validates the changes
        updated = replace(current, **changes)

        sql = """
            UPDATE applications
            SET company = ?, role = ?, application_date = ?, status = ?,
                priority = ?, job_url = ?, notes = ?, updated_at = datetime('now')
            WHERE id = ?
        """
        params = (updated.company, updated.role, updated.application_date,
                  updated.status.value, updated.priority,
                  updated.job_url, updated.notes, app_id)
        try:
            with closing(get_connection(self.db_path)) as conn:
                with conn:
                    conn.execute(sql, params)
        except sqlite3.IntegrityError as exc:
            raise self._translate_integrity_error(exc, updated) from exc
        return updated

    # ---------- Delete ----------
    def delete_application(self, app_id: int) -> None:
        with closing(get_connection(self.db_path)) as conn:
            with conn:
                cursor = conn.execute(
                    "DELETE FROM applications WHERE id = ?", (app_id,)
                )
        if cursor.rowcount == 0:
            raise ApplicationNotFoundError(f"No application with id {app_id}")

    # ---------- Helpers ----------
    @staticmethod
    def _row_to_application(row) -> JobApplication:
        return JobApplication(
            id=row["id"],
            company=row["company"],
            role=row["role"],
            application_date=row["application_date"],
            status=Status.from_string(row["status"]),
            priority=row["priority"],
            job_url=row["job_url"],
            notes=row["notes"],
        )

    @staticmethod
    def _translate_integrity_error(exc, app):
        if "UNIQUE" in str(exc):
            return DuplicateApplicationError(
                f"Already applied to {app.company} for {app.role} on {app.application_date}"
            )
        return exc
