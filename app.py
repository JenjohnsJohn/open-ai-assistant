import json
import os
from pathlib import Path
import shlex
import sys
import tempfile


def save(path, data):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False)
    os.replace(file.name, path)


def run(folder, command):
    path = folder / STATE
    backup = folder / (STATE + ".backup")
    if command == "restore":
        data = json.loads(backup.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("invalid backup")
        save(path, data)
        return data
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if command == "backup":
        save(backup, data)
        return "backup saved"
    if command == "show":
        return data
    args = shlex.split(command)
    if not args:
        raise ValueError("missing command")
    output = handle(data, *args)
    save(path, data)
    return output


STATE = "open-ai-assistant.json"
HELP = "add \"task\" | done ID | plan"

import http.client


def generate(prompt):
    model = os.environ.get("LOCAL_MODEL")
    if not model:
        return {"preview": prompt}
    client = http.client.HTTPConnection("127.0.0.1", 11434, timeout=60)
    try:
        body = json.dumps({"model": model, "prompt": prompt, "stream": False})
        client.request("POST", "/api/generate", body, {"Content-Type":"application/json"})
        response = client.getresponse()
        if response.status != 200:
            raise ValueError("model unavailable")
        return json.loads(response.read(2_000_000))["response"]
    except http.client.HTTPException as error:
        raise ValueError("model request failed") from error
    finally:
        client.close()

def handle(data, action, *args):
    tasks = data.setdefault("tasks", [])
    if action == "add" and len(args) == 1:
        tasks.append({"title":args[0], "done":False})
        return len(tasks)
    if action == "done" and len(args) == 1 and 1 <= int(args[0]) <= len(tasks):
        tasks[int(args[0])-1]["done"] = True
        return "completed"
    if action == "plan":
        pending = [row["title"] for row in tasks if not row["done"]]
        data["plan"] = generate("Plan these tasks: " + ", ".join(pending))
        return data["plan"]
    raise ValueError("invalid task")


if __name__ == "__main__":
    print(HELP)
    print("show | backup | restore | quit")
    for line in sys.stdin:
        if line.strip() == "quit":
            break
        try:
            print(json.dumps(run(Path.cwd(), line.strip()), ensure_ascii=True))
        except (ValueError, KeyError, TypeError, OSError, IndexError, OverflowError) as error:
            print("Check input or local data:", type(error).__name__)
