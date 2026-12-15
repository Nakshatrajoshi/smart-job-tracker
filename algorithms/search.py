"""Searching algorithms: linear search and hash-map (dict) index."""

VALID_FIELDS = ("company", "role")


def linear_search_by_text(applications, query, field):
    """Return all applications whose `field` contains `query` (case-insensitive).

    Linear search: check every element one by one.
    Time: O(n * m) where n = number of applications, m = text length
    (effectively O(n) for short text). Space: O(k) for the k matches.
    """
    if field not in VALID_FIELDS:
        raise ValueError(f"field must be one of {VALID_FIELDS}, got {field!r}")
    if not isinstance(query, str):
        raise ValueError("query must be a string")

    cleaned_query = query.strip().lower()
    # Design decision: an empty query matches nothing. "Show everything" is a
    # different action (get_all_applications), so we do not mix the two.
    if not cleaned_query:
        return []

    results = []
    for application in applications:
        value = getattr(application, field)
        if value is None:  # defensive: skip missing values instead of crashing
            continue
        if cleaned_query in value.lower():
            results.append(application)
    return results


def build_id_index(applications):
    """Return {id: application} for O(1) average lookup by id.

    Time to build: O(n). Space: O(n). Each later lookup: O(1) on average.
    """
    index = {}
    for application in applications:
        if application.id is not None:  # unsaved objects have no id yet
            index[application.id] = application
    return index
