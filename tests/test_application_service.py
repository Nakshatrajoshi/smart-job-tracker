import pytest

from database import init_db
from models import JobApplication, Status
from services.application_service import (
    ApplicationNotFoundError,
    ApplicationService,
    DuplicateApplicationError,
)


@pytest.fixture
def service(tmp_path):
    db_path = str(tmp_path / "test.db")  # fresh DB for every test
    init_db(db_path)
    return ApplicationService(db_path)


def make_app(**overrides):
    data = {"company": "Google", "role": "Backend Dev", "application_date": "2026-12-15"}
    data.update(overrides)
    return JobApplication(**data)


def test_add_assigns_id_and_defaults(service):
    saved = service.add_application(make_app())
    assert saved.id == 1
    assert saved.status == Status.APPLIED
    assert saved.priority == 3


def test_duplicate_is_rejected_case_insensitive(service):
    service.add_application(make_app())
    with pytest.raises(DuplicateApplicationError):
        service.add_application(make_app(company="  google ", role="backend dev"))


@pytest.mark.parametrize("bad", [
    {"company": "   "},
    {"role": ""},
    {"application_date": "2026-13-45"},
    {"application_date": "15/12/2026"},
    {"priority": 0},
    {"priority": 9},
    {"status": "Ghosted"},
])
def test_invalid_input_is_rejected(bad):
    with pytest.raises(ValueError):
        make_app(**bad)


def test_get_missing_id_raises(service):
    with pytest.raises(ApplicationNotFoundError):
        service.get_application(999)


def test_get_all_empty(service):
    assert service.get_all_applications() == []


def test_update_changes_fields(service):
    saved = service.add_application(make_app())
    service.update_application(saved.id, status="interview", priority=1)
    fetched = service.get_application(saved.id)
    assert fetched.status == Status.INTERVIEW
    assert fetched.priority == 1


def test_update_invalid_value_leaves_row_unchanged(service):
    saved = service.add_application(make_app())
    with pytest.raises(ValueError):
        service.update_application(saved.id, priority=99)
    assert service.get_application(saved.id).priority == 3


def test_update_missing_id_raises(service):
    with pytest.raises(ApplicationNotFoundError):
        service.update_application(999, priority=2)


def test_delete_removes_row(service):
    saved = service.add_application(make_app())
    service.delete_application(saved.id)
    with pytest.raises(ApplicationNotFoundError):
        service.get_application(saved.id)


def test_delete_missing_id_raises(service):
    with pytest.raises(ApplicationNotFoundError):
        service.delete_application(999)
