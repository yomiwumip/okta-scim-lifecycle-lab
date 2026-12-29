import copy
import logging
import os
from dotenv import load_dotenv

load_dotenv(override=True)
import uuid

from flask import Flask, jsonify, request
from authentication import require_bearer_token

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("scim")

USERS = {}
GROUPS = {}

USER_SCHEMA = "urn:ietf:params:scim:schemas:core:2.0:User"
GROUP_SCHEMA = "urn:ietf:params:scim:schemas:core:2.0:Group"
LIST_SCHEMA = "urn:ietf:params:scim:api:messages:2.0:ListResponse"
ERROR_SCHEMA = "urn:ietf:params:scim:api:messages:2.0:Error"


def scim_response(data, status=200):
    response = jsonify(data)
    response.status_code = status
    response.content_type = "application/scim+json"
    return response


def scim_error(detail, status):
    return scim_response({
        "schemas": [ERROR_SCHEMA],
        "status": str(status),
        "detail": detail
    }, status)


def clean_user(data):
    user = copy.deepcopy(data)
    user["schemas"] = [USER_SCHEMA]
    user.pop("id", None)
    user.pop("meta", None)
    user.setdefault("active", True)
    return user


@app.get("/")
def health():
    return jsonify({
        "application": "Enterprise SCIM 2.0 Lab",
        "status": "running",
        "version": "1.0.0"
    })


@app.get("/scim/v2/ServiceProviderConfig")
@require_bearer_token
def service_provider_config():
    return scim_response({
        "schemas": [
            "urn:ietf:params:scim:schemas:core:2.0:ServiceProviderConfig"
        ],
        "patch": {"supported": True},
        "bulk": {"supported": False, "maxOperations": 0, "maxPayloadSize": 0},
        "filter": {"supported": True, "maxResults": 100},
        "changePassword": {"supported": False},
        "sort": {"supported": False},
        "etag": {"supported": False},
        "authenticationSchemes": [{
            "type": "oauthbearertoken",
            "name": "Bearer Token",
            "description": "HTTP Bearer token authentication",
            "primary": True
        }]
    })


@app.route("/scim/v2/Users", methods=["GET", "POST"])
@require_bearer_token
def users():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}

        if not data.get("userName"):
            return scim_error("userName is required", 400)

        username = data["userName"].lower()
        if any(u["userName"].lower() == username for u in USERS.values()):
            return scim_error("User already exists", 409)

        user = clean_user(data)
        user["id"] = str(uuid.uuid4())
        user["meta"] = {
            "resourceType": "User",
            "created": "2026-12-29T00:00:00Z",
            "lastModified": "2026-12-29T00:00:00Z"
        }
        USERS[user["id"]] = user
        logger.info("Created SCIM user: %s", user["userName"])
        return scim_response(user, 201)

    resources = list(USERS.values())
    filter_value = request.args.get("filter", "")

    if filter_value.lower().startswith('username eq "'):
        username = filter_value.split('"')[1].lower()
        resources = [
            u for u in resources
            if u.get("userName", "").lower() == username
        ]

    start = max(int(request.args.get("startIndex", 1)), 1)
    count = min(max(int(request.args.get("count", 100)), 0), 100)
    page = resources[start - 1:start - 1 + count] if count else []

    return scim_response({
        "schemas": [LIST_SCHEMA],
        "totalResults": len(resources),
        "startIndex": start,
        "itemsPerPage": len(page),
        "Resources": page
    })


@app.route("/scim/v2/Users/<user_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
@require_bearer_token
def user_detail(user_id):
    user = USERS.get(user_id)

    if not user:
        return scim_error("User not found", 404)

    if request.method == "GET":
        return scim_response(user)

    if request.method == "DELETE":
        user["active"] = False
        logger.info("Deactivated SCIM user: %s", user_id)
        return "", 204

    data = request.get_json(silent=True) or {}

    if request.method == "PUT":
        updated = clean_user(data)
        updated["id"] = user_id
        updated["meta"] = user["meta"]
        USERS[user_id] = updated
        logger.info("Updated SCIM user: %s", user_id)
        return scim_response(updated)

    
    operations = data.get("Operations", [])

    for operation in operations:
        op = operation.get("op", "").lower()
        path = (operation.get("path") or "").lower()
        value = operation.get("value")

        if op not in ("add", "replace", "remove"):
            return scim_error("Unsupported PATCH operation", 400)

        # Handle direct attribute updates
        if path == "active":
            user["active"] = False if op == "remove" else bool(value)

        # Handle object-based attribute updates
        elif isinstance(value, dict):
            for key, item in value.items():
                if key.lower() not in ("id", "meta", "schemas"):
                    user[key] = item

        # Handle other attribute paths
        elif path:
            user[path] = value

    logger.info(
        "Patched SCIM user %s; active=%s",
        user_id,
        user.get("active")
    )

    return scim_response(user)



@app.route("/scim/v2/Groups", methods=["GET", "POST"])
@require_bearer_token
def groups():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}

        if not data.get("displayName"):
            return scim_error("displayName is required", 400)

        group = copy.deepcopy(data)
        group["schemas"] = [GROUP_SCHEMA]
        group["id"] = str(uuid.uuid4())
        group.setdefault("members", [])
        GROUPS[group["id"]] = group

        logger.info("Created SCIM group: %s", group["displayName"])
        return scim_response(group, 201)

    resources = list(GROUPS.values())
    return scim_response({
        "schemas": [LIST_SCHEMA],
        "totalResults": len(resources),
        "startIndex": 1,
        "itemsPerPage": len(resources),
        "Resources": resources
    })


@app.route("/scim/v2/Groups/<group_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
@require_bearer_token
def group_detail(group_id):
    group = GROUPS.get(group_id)

    if not group:
        return scim_error("Group not found", 404)

    if request.method == "GET":
        return scim_response(group)

    if request.method == "DELETE":
        del GROUPS[group_id]
        return "", 204

    data = request.get_json(silent=True) or {}

    if request.method == "PUT":
        updated = copy.deepcopy(data)
        updated["schemas"] = [GROUP_SCHEMA]
        updated["id"] = group_id
        GROUPS[group_id] = updated
        return scim_response(updated)

    for operation in data.get("Operations", []):
        path = operation.get("path", "")
        value = operation.get("value", [])

        if path == "members" and operation.get("op", "").lower() == "replace":
            group["members"] = value
        elif path == "members" and operation.get("op", "").lower() == "add":
            group["members"].extend(value)

    return scim_response(group)


if __name__ == "__main__":
    if not os.getenv("SCIM_TOKEN"):
        raise RuntimeError("Set SCIM_TOKEN before starting the server")

    app.run(host="127.0.0.1", port=5000, debug=False)

