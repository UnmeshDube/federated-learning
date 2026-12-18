"""Allow only reviewed RPC fields and bounded, finite vectors."""
import math

from federation.aggregation.fedavg import valid

ERRORS = {"Not accepted", "Offline", "Budget exhausted", "Stale", "Unavailable",
          "Invalid action", "Invalid", "Timeout", "Ledger unavailable"}


def allowed_request(body):
    if type(body) is not dict:
        return False
    action = body.get("action")
    if action == "ping":
        return set(body) == {"action"}
    if action not in ("invite", "publish", "train"):
        return False
    run = body.get("id")
    if not isinstance(run, str) or len(run) != 16 or not isinstance(body.get("plan"), dict):
        return False
    fields = {"action", "id", "plan"}
    if action != "invite":
        fields.update(("state", "version"))
        state = body.get("state")
        if not isinstance(state, (list, tuple)) or not 0 < len(state) <= 49:
            return False
        if not valid(tuple(state), len(state)):
            return False
        if type(body.get("version")) is not int or body["version"] < 0:
            return False
    if action == "train":
        fields.add("attempt")
        if type(body.get("attempt")) is not int or body["attempt"] < 1:
            return False
    return fields == set(body)


def filter_reply(action, reply, size):
    invalid = {"error": "Invalid"}
    if type(reply) is not dict:
        return invalid
    if set(reply) == {"error"}:
        return reply if isinstance(reply["error"], str) and reply["error"] in ERRORS else invalid
    if action == "ping" and set(reply) == {"online"} and type(reply["online"]) is bool:
        return reply
    if action == "invite" and set(reply) == {"status"}:
        return reply if reply["status"] in ("Invited", "Accepted", "Declined") else invalid
    if action == "publish" and reply == {"saved": True}:
        return {"saved": True}
    if action != "train" or set(reply) != {"delta", "epsilon", "token"}:
        return invalid
    delta, cost, token = reply["delta"], reply["epsilon"], reply["token"]
    if not isinstance(delta, list) or not valid(tuple(delta), size):
        return invalid
    if type(cost) not in (float, int) or not 0 <= cost <= 8 or not math.isfinite(cost):
        return invalid
    if not isinstance(token, str) or len(token) != 64:
        return invalid
    return reply
