#!/usr/bin/env python3
"""Check saved records, sessions and notifications after Compose recreation."""
import http.cookiejar
import json
import os
from pathlib import Path
import sys
import time
import urllib.request
import uuid

BASE = os.environ.get("TASKFLOW_URL", "http://localhost:3000").rstrip("/")
jar = http.cookiejar.CookieJar()
client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def request(path, method="GET", body=None):
    headers = {"Accept": "application/json"}
    data = None
    if method != "GET":
        headers["Origin"] = BASE
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    with client.open(urllib.request.Request(
        BASE + path, data=data, headers=headers, method=method
    ), timeout=15) as response:
        return json.load(response)


def event_for(task_id):
    for _ in range(40):
        events = request("/api/notifications")["items"]
        found = next((item for item in events if item["taskId"] == task_id), None)
        if found:
            return found["id"]
        time.sleep(0.25)
    raise AssertionError("Persisted notification is missing")


def main():
    mode, filename = sys.argv[1:]
    path = Path(filename)
    if mode == "seed":
        request("/api/auth/login", "POST", {
            "email": os.environ.get("DEMO_EMAIL", "alex@taskflow.local"),
            "password": os.environ.get("DEMO_PASSWORD", "taskflow-local-demo"),
        })
        project = request("/api/projects", "POST", {
            "name": "Persistence check " + uuid.uuid4().hex[:8],
        })
        task = request("/api/tasks", "POST", {
            "projectId": project["id"], "title": "Survive container recreation",
        })
        task = request("/api/tasks/" + task["id"], "PATCH", {"status": "done"})
        event_id = event_for(task["id"])
        cookie_path = Path(str(path) + ".cookies")
        saved = http.cookiejar.LWPCookieJar(str(cookie_path))
        for cookie in jar:
            saved.set_cookie(cookie)
        cookie_path.touch(mode=0o600)
        saved.save(ignore_discard=True)
        path.write_text(json.dumps({
            "project": project["id"], "task": task["id"], "event": event_id,
        }))
        print("PASS: saved project, completed task, event and session for restart")
    elif mode == "check":
        saved = http.cookiejar.LWPCookieJar(str(path) + ".cookies")
        saved.load(ignore_discard=True)
        for cookie in saved:
            jar.set_cookie(cookie)
        state = json.loads(path.read_text())
        request("/api/auth/me")
        assert request("/api/projects/" + state["project"])["id"] == state["project"]
        task = request("/api/tasks/" + state["task"])
        assert task["status"] == "done" and task["projectId"] == state["project"]
        assert any(item["id"] == state["event"]
                   for item in request("/api/notifications")["items"])
        path.unlink()
        Path(str(path) + ".cookies").unlink()
        print("PASS: PostgreSQL records, Redis session and notification survived recreation")
    else:
        raise SystemExit("Usage: persistence_smoke.py seed|check STATE_FILE")


if __name__ == "__main__":
    main()
