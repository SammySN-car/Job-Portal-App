from flask import request


def json_body():
    """The request's JSON object, or {} when the body is missing, malformed or not an object.

    `request.get_json() or {}` lets a JSON list or string through, and the
    first `.get` on it then fails with a 500.
    """
    data=request.get_json(silent=True)
    return data if isinstance(data,dict) else {}


def text(data,key):
    """A stripped string field, '' when absent. Raises ValueError for non-string values."""
    value=data.get(key)
    if value is None:
        return ''
    if not isinstance(value,str):
        raise ValueError(f'{key} must be text')
    return value.strip()
