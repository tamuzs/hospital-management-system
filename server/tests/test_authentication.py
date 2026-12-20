import logging

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from app.core.authentication import require_role
from app.enums.role import Role


# check_role needs a request to check if this role can do this request
# A fake request, not a real call through the app: this tests only the role check, without a token,
# routing or a database, so a bug elsewhere can't make it fail and a failure points right here.
def fake_request() -> Request:
    return Request(
        {"type": "http", "method": "DELETE", "path": "/api/patients/4", "headers": [], "query_string": b""}
    )


def test_nurse_is_denied_a_forbidden_action(nurse, caplog):
    check_role = require_role(Role.SECRETARY)

    # caplog collects the log lines written inside the with block
    with caplog.at_level(logging.WARNING, logger="auth"), pytest.raises(HTTPException) as error:
        check_role(fake_request(), nurse)

    assert error.value.status_code == 403
    assert caplog.records[0].context == {
        "event": "permission_denied",
        "staff_id": 2,
        "username": "nurse_joy",
        "role": Role.NURSE,
        "method": "DELETE",
        "path": "/api/patients/4",
    }
