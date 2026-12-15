from types import SimpleNamespace

import pytest

from algorithms.search import build_id_index, linear_search_by_text
from models import JobApplication


@pytest.fixture
def apps():
    return [
        JobApplication("Google", "Backend Dev", "2026-12-15", id=1),
        JobApplication("google", "Data Eng", "2026-12-16", id=2),
        JobApplication("Meta", "SDE", "2026-12-17", id=3),
    ]


def test_partial_case_insensitive_company_match(apps):
    result = linear_search_by_text(apps, "GOO", "company")
    assert [a.id for a in result] == [1, 2]


def test_search_by_role(apps):
    result = linear_search_by_text(apps, "data", "role")
    assert [a.id for a in result] == [2]


def test_no_match_returns_empty_list(apps):
    assert linear_search_by_text(apps, "xyz", "role") == []


def test_empty_application_list():
    assert linear_search_by_text([], "goo", "company") == []


@pytest.mark.parametrize("query", ["", "   "])
def test_empty_query_returns_empty_list(apps, query):
    assert linear_search_by_text(apps, query, "company") == []


def test_query_with_extra_spaces_is_trimmed(apps):
    result = linear_search_by_text(apps, "  meta ", "company")
    assert [a.id for a in result] == [3]


def test_invalid_field_raises(apps):
    with pytest.raises(ValueError):
        linear_search_by_text(apps, "goo", "salary")


def test_non_string_query_raises(apps):
    with pytest.raises(ValueError):
        linear_search_by_text(apps, None, "company")


def test_none_field_value_is_skipped():
    broken = SimpleNamespace(company=None, role="SDE", id=9)
    assert linear_search_by_text([broken], "goo", "company") == []


def test_build_id_index_maps_ids(apps):
    index = build_id_index(apps)
    assert index[3].company == "Meta"
    assert set(index) == {1, 2, 3}


def test_build_id_index_empty_and_missing_id(apps):
    assert build_id_index([]) == {}
    assert build_id_index(apps).get(999) is None
