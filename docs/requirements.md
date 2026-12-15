# Smart Job Application Tracker: Requirements (Version 1)

## 1. Functional requirements
1. User can add a job application (company, role, date, status, priority).
2. User can update any field of an existing application.
3. User can delete an application by ID.
4. User can view all applications.
5. User can search applications by company, role, or ID (case-insensitive).
6. User can sort applications by application date or priority.
7. User can add follow-up reminders to an application.
8. User can see upcoming follow-ups, earliest due date first.
9. User can track status: Applied, Assessment, Interview, Selected, Rejected, On Hold.
10. User can view statistics (count per status, per company, total).

## 2. Data fields
Application: id (auto), company (required), role (required), application_date
(required, YYYY-MM-DD), status (required, default Applied), priority (required,
1-5, default 3), job_url (optional), notes (optional), created_at, updated_at.

Follow-up: id (auto), application_id (required), due_date (required, YYYY-MM-DD),
note (optional), is_done (0/1, default 0).

## 3. Business rules
- Duplicate: same company + role + application_date, compared case-insensitively
  after trimming spaces. Reason: the same person can apply to the same company
  again on a different date.
- Status transitions: any status can change to any other. Reason: real life is
  messy (Rejected -> Interview happens) and fewer rules mean fewer bugs in V1.
- Delete: deleting an application also deletes its follow-ups (cascade).
  Reason: a follow-up without an application is orphan data.
- Priority: 1 = highest, 5 = lowest. Reason: matches min-heap ordering.
- A follow-up due date cannot be earlier than its application date.

## 4. Invalid inputs (rejected with a clear error message)
- Empty or whitespace-only company or role
- Date not in YYYY-MM-DD or not a real date (e.g. 2026-13-45)
- Priority outside 1-5
- Status not in the allowed list
- Update/delete/search by an ID that does not exist
- Duplicate application
- Follow-up due date before application date

## 5. Out of scope for Version 1
Web/API layer, authentication, multiple users, email notifications, Docker.
These are planned for Version 2.