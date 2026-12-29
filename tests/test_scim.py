import os
import sys
from pathlib import Path

# Isolate automated test authentication
os.environ["SCIM_TOKEN"] = "test-secret"

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "application")
)

import scim_server


# Enterprise demonstration identity
USER_DATA = {
    "userName": "amara.okafor@example.com",
    "displayName": "Amara Okafor",
    "name": {
        "givenName": "Amara",
        "familyName": "Okafor"
    },
    "title": "Identity Engineer",
    "department": "Identity & Security",
    "active": True
}


def setup_function():
    scim_server.USERS.clear()
    scim_server.GROUPS.clear()


def client():
    return scim_server.app.test_client()


def headers():
    return {"Authorization": "Bearer test-secret"}


def test_health():
    assert client().get("/").status_code == 200


def test_authentication_required():
    assert client().get("/scim/v2/Users").status_code == 401


def test_joiner_create_user():
    response = client().post(
        "/scim/v2/Users",
        headers=headers(),
        json=USER_DATA
    )

    assert response.status_code == 201
    assert response.json["displayName"] == "Amara Okafor"
    assert response.json["userName"] == "amara.okafor@example.com"


def test_mover_update_user():
    c = client()

    created = c.post(
        "/scim/v2/Users",
        headers=headers(),
        json=USER_DATA
    )

    user_id = created.json["id"]

    updated = c.put(
        f"/scim/v2/Users/{user_id}",
        headers=headers(),
        json={
            **USER_DATA,
            "title": "Senior IAM Engineer",
            "department": "Cloud Security"
        }
    )

    assert updated.status_code == 200
    assert updated.json["title"] == "Senior IAM Engineer"
    assert updated.json["department"] == "Cloud Security"


def test_leaver_deactivate_user():
    c = client()

    created = c.post(
        "/scim/v2/Users",
        headers=headers(),
        json=USER_DATA
    )

    user_id = created.json["id"]

    response = c.patch(
        f"/scim/v2/Users/{user_id}",
        headers=headers(),
        json={
            "Operations": [
                {
                    "op": "replace",
                    "path": "active",
                    "value": False
                }
            ]
        }
    )

    assert response.status_code == 200
    assert response.json["active"] is False


def test_group_creation():
    response = client().post(
        "/scim/v2/Groups",
        headers=headers(),
        json={
            "displayName": "IAM Engineering",
            "members": []
        }
    )

    assert response.status_code == 201
    assert response.json["displayName"] == "IAM Engineering"
