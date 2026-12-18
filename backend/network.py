import hashlib
import json
import secrets
import threading
import time

import httpx
from fastapi import FastAPI, HTTPException, Request, Response

from backend.contracts import allowed_request, filter_reply
from backend.monitor import resources
from backend.registry import register, roster
from backend.service import Command
from backend.transport import send
from federation.aggregation.fedavg import Update, decide
from hospital.datasets.cohorts import validation_cases
from hospital.training import fit, reserve, snapshot
from ml.catalog import MODELS, acceptable, build, dataset, evaluate, validation, vector

FAULTS = ["Offline", "Invalid shape", "Duplicate", "Stale", "Extreme", "No quorum",
          "Corrupt labels", "Budget exhausted", "Incompatible", "Timeout", "Slow", "Nonfinite"]


def digest(work):
    return hashlib.sha256(json.dumps(work, sort_keys=True).encode()).hexdigest()


class Network:
    def __init__(self, store):
        self.db = store
        self.lock = threading.Lock()
        self.controls: dict[str, str] = {}
        self.internal = FastAPI(docs_url=None, openapi_url=None)
        self.internal.post("/work")(self.work)

        @self.internal.middleware("http")
        async def limit(request: Request, call_next):
            size = request.headers.get("content-length", "")
            if not size.isdecimal() or len(size) > 5 or int(size) > 16384:
                return Response(status_code=413)
            return await call_next(request)

        if not store.site:
            for row in store.entries("run:"):
                if row["status"] == "Running":
                    row["status"] = "Interrupted"
                    store.put("run:" + row["id"], row)

    def work(self, body: dict):
        with self.lock:
            db = self.db
            if not allowed_request(body):
                return {"error": "Invalid"}
            if body["action"] == "ping":
                return {"online": db.get("online", True)}
            if not db.get("online", True):
                return {"error": "Offline"}
            key = "run:" + body["id"]
            row = db.get(key)
            plan = Command(**body["plan"])
            if db.site not in plan.roster or plan.model not in MODELS:
                return {"error": "Invalid"}
            if body["action"] == "invite" and not row:
                row = {"id": body["id"], "plan": body["plan"], "status": "Invited"}
                db.put(key, row)
            if body["action"] == "invite" and row:
                return {"status": row["status"]}
            if not row or row["plan"] != body["plan"] or row["status"] != "Accepted":
                return {"error": "Not accepted"}
            if body["action"] not in ("train", "publish"):
                return {"error": "Invalid action"}
            model = plan.model
            state = body["state"]
            net = build(model, state)
            train, test = db.data(model, plan)
            if body["action"] == "publish":
                baseline = row.get("baseline")
                if baseline:
                    row["local_metrics"] = evaluate(model, build(model, baseline), train, test)
                row.update(metrics=evaluate(model, net, train, test), version=body["version"],
                           state=state)
                db.put(key, row)
                return {"saved": True}
            attempt = body["attempt"]
            token = digest(body)
            if row.get("attempt", 0) >= attempt:
                if row.get("token") == token:
                    return row["reply"]
                return {"error": "Stale"}
            fault = plan.fault if plan.target == db.site else ""
            if fault in ("Slow", "Timeout"):
                time.sleep(1)
                if fault == "Timeout":
                    return {"error": "Timeout"}
            if fault == "Corrupt labels":
                train = train[0], 1 - train[1]
            try:
                if plan.noise:
                    cost = reserve(db.path, plan.steps, plan.noise,
                                   0 if fault == "Budget exhausted" else db.get("budget", 8))
                else:
                    cost = 0
            except ValueError as error:
                if str(error) == "budget exhausted":
                    return {"error": "Budget exhausted"}
                return {"error": "Ledger unavailable"}
            baseline = row.get("baseline", state)
            row["baseline"] = fit(model, baseline, train, plan.steps,
                                  seed=42 + attempt*100 + db.site, rate=plan.rate)
            row["baseline_steps"] = row.get("baseline_steps", 0) + plan.steps
            new = fit(model, state, train, plan.steps, plan.noise,
                      seed=42 + attempt * 100 + db.site, rate=plan.rate, clip=plan.clip)
            reply = {"token": token, "delta": [x-y for x, y in zip(new, state)], "epsilon": cost}
            row.update(attempt=attempt, reply=reply, token=token)
            db.put(key, row)
            return reply

    def contact(self, site, payload, row=None):
        try:
            reply, down, up = send(self.db.root.parent, site, payload)
            if row is not None:
                row["bytes"] += up + down
                row["upload"] = row.get("upload", 0) + up
                row["download"] = row.get("download", 0) + down
            return filter_reply(payload["action"], reply, len(payload.get("state", [])))
        except httpx.TimeoutException:
            return {"error": "Timeout"}
        except (httpx.HTTPError, ValueError, OSError, RuntimeError, TypeError):
            return {"error": "Unavailable"}

    def __call__(self, action, cmd):
        db = self.db
        key = "run:" + cmd.run
        if action == "status":
            if db.site:
                return {"online": db.get("online", True), "budget": db.get("budget", 8),
                        **snapshot(db.path)}
            names, sizes = roster(db.root.parent)
            return {"names": names, "counts": sizes, "nodes": [self.contact(i, {"action": "ping"}).get("online", False)
                              for i in range(1, len(names))], "faults": FAULTS}
        with self.lock:
            row = db.get(key)
            if db.site:
                if action == "budget":
                    db.put("budget", cmd.budget)
                    return {}
                if action == "toggle":
                    db.put("online", not db.get("online", True))
                    return {}
                if row and action in ("accept", "decline"):
                    row["status"] = "Accepted" if action == "accept" else "Declined"
                    db.put(key, row)
                    return {}
                raise HTTPException(403)
            if action == "register":
                try:
                    return {"site": register(db.root.parent, cmd.name, cmd.patients)}
                except ValueError as error:
                    raise HTTPException(422, str(error)) from error
            if action == "create":
                sizes = roster(db.root.parent)[1]
                if cmd.model not in MODELS or (cmd.noise and cmd.noise < 1):
                    raise HTTPException(422)
                if len(cmd.roster) < 2 or len(set(cmd.roster)) != len(cmd.roster) or not set(
                        cmd.roster).issubset(range(1, len(sizes)+1)):
                    raise HTTPException(422)
                run = secrets.token_hex(8)
                state = vector(build(cmd.model))
                if cmd.pretrain:
                    if not cmd.noise:
                        raise HTTPException(422)
                    public = dataset(validation_cases(671345), cmd.model)
                    state = fit(cmd.model, state, public, 200, seed=1007)
                row = {"id": run, "plan": cmd.model_dump(), "versions": [state], "bytes": 0,
                       "status": "Inviting", "events": [], "version": 0}
                row["counts"] = {str(i): sizes[i-1] * 4 // 5 for i in cmd.roster}
                self.invite(row)
                db.put("run:" + run, row)
                return {}
            if row and action in ("pause", "stop") and row["status"] == "Running":
                self.controls[key] = action
                return {}
            if not row or row["status"] == "Running":
                raise HTTPException(409)
            if action == "refresh":
                self.invite(row)
                db.put(key, row)
                return {}
            if action == "rollback" and cmd.version < len(row["versions"]):
                row["version"] = cmd.version
                row["status"] = "Restored"
                self.publish(row)
                db.put(key, row)
                return {}
            if action != "start":
                raise HTTPException(403)
            self.controls.pop(key, None)
            row["status"] = "Running"
            db.put(key, row)
            threading.Thread(target=self.run, args=(row,), daemon=True).start()
            return {}

    def invite(self, row):
        answers = {}
        for i in row["plan"].get("roster", range(1, 6)):
            reply = self.contact(i, {"action": "invite", "id": row["id"],
                                     "plan": row["plan"]}, row)
            answers[str(i)] = reply.get("status", reply.get("error", "Unavailable"))
        row["answers"] = answers

    def publish(self, row):
        for i in row["plan"].get("roster", range(1, 6)):
            self.contact(i, {"action": "publish", "id": row["id"], "plan": row["plan"],
                             "state": row["versions"][row["version"]],
                             "version": row["version"]}, row)

    def run(self, row):
        key = "run:" + row["id"]
        plan = Command(**row["plan"])
        sizes = roster(self.db.root.parent)[1]
        counts = row.get("counts") or {str(i): sizes[i-1] * 4 // 5 for i in plan.roster}
        try:
            remaining = row.get("remaining", plan.rounds)
            for index in range(remaining):
                signal = self.controls.pop(key, None)
                if signal:
                    row["status"] = "Paused" if signal == "pause" else "Stopped"
                    if signal == "pause":
                        row["remaining"] = remaining - index
                    else:
                        row.pop("remaining", None)
                    self.publish(row)
                    self.db.put(key, row)
                    return
                started = time.monotonic()
                deadline = started + plan.timeout
                cpu = resources()["cpu_seconds"]
                previous_up = row.get("upload", 0)
                previous_down = row.get("download", 0)
                base = tuple(row["versions"][row["version"]])
                attempt = len(row["events"]) + 1
                body = {"action": "train", "id": row["id"], "attempt": attempt,
                        "plan": row["plan"], "version": row["version"], "state": base}
                token = digest(body)
                updates = []
                notes = {}
                spent = {}
                for site in counts:
                    i = int(site)
                    fault = plan.fault if plan.target == i else ""
                    if fault == "Offline" or (plan.fault == "No quorum" and plan.roster.index(i) >= len(counts)//2):
                        notes[site] = fault or "Offline"
                        continue
                    if time.monotonic() >= deadline:
                        notes[site] = "Round deadline"
                        continue
                    row["active_site"] = site
                    self.db.put(key, row)
                    reply = self.contact(i, body, row)
                    if time.monotonic() >= deadline:
                        notes[site] = "Late reply"
                        continue
                    if set(reply) != {"token", "delta", "epsilon"}:
                        notes[site] = reply.get("error", "Invalid")
                        continue
                    delta = tuple(reply["delta"])
                    if fault == "Invalid shape":
                        delta = delta[:-1]
                    if fault == "Nonfinite":
                        delta = (float("nan"),) * len(base)
                    if fault == "Extreme":
                        delta = (100.,) * len(base)
                    tag = "" if fault in ("Stale", "Incompatible") else reply["token"]
                    update = Update(site, tag, delta)
                    updates.extend([update] * (2 if fault == "Duplicate" else 1))
                    spent[site] = reply["epsilon"]
                row.pop("active_site", None)
                old = validation(plan.model, base)
                result = decide(base, token, counts, updates,
                                lambda _, w, old=old: acceptable(plan.model, old, validation(plan.model, w)))
                if result.reason == "accepted":
                    row["version"] = len(row["versions"])
                    row["versions"].append(result.state)
                row["events"].append({"attempt": attempt, "decision": result.reason,
                                      "version": row["version"], "shares": result.shares,
                                      "errors": notes, "rejected": result.rejected,
                                      "validation": validation(plan.model, result.state),
                                      "upload": row.get("upload", 0) - previous_up,
                                      "download": row.get("download", 0) - previous_down,
                                      "cpu_seconds": resources()["cpu_seconds"] - cpu,
                                      "rss_mib": resources()["rss_mib"],
                                      "epsilon": spent, "seconds": time.monotonic() - started})
                self.db.put(key, row)
                self.db.audit(result.reason, "coordinator")
                if result.rejected:
                    self.db.audit("Contribution rejected", "coordinator")
                if result.reason != "accepted":
                    break
            self.publish(row)
            row.pop("remaining", None)
            row["status"] = "Finished"
        except (httpx.HTTPError, ValueError, OSError, RuntimeError, TypeError):
            row["status"] = "Interrupted"
        self.db.put(key, row)
