from dataclasses import dataclass
from enum import Enum
from typing import Optional

from utils.validators import validate_date, validate_priority, validate_text


class Status(Enum):
    APPLIED = "Applied"
    ASSESSMENT = "Assessment"
    INTERVIEW = "Interview"
    SELECTED = "Selected"
    REJECTED = "Rejected"
    ON_HOLD = "On Hold"

    @classmethod
    def from_string(cls, value):
        """Accept a Status or a case-insensitive string like 'interview'."""
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            for status in cls:
                if status.value.lower() == value.strip().lower():
                    return status
        allowed = ", ".join(s.value for s in cls)
        raise ValueError(f"Invalid status {value!r}. Allowed: {allowed}")


@dataclass
class JobApplication:
    # Required fields first: a dataclass cannot have a non-default field
    # after a field that has a default.
    company: str
    role: str
    application_date: str
    status: Status = Status.APPLIED
    priority: int = 3  # 1 = highest, 5 = lowest
    job_url: Optional[str] = None
    notes: Optional[str] = None
    id: Optional[int] = None  # assigned by the database

    def __post_init__(self):
        # Runs after __init__, so an invalid object can never exist.
        self.company = validate_text(self.company, "company")
        self.role = validate_text(self.role, "role")
        self.application_date = validate_date(self.application_date, "application_date")
        self.status = Status.from_string(self.status)
        self.priority = validate_priority(self.priority)
