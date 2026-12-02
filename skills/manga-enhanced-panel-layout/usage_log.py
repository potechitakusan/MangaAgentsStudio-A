"""Record which parts of the skill a job really used (a development aid; off by default).

Every script of the skill calls record() once. Nothing is written unless the environment variable
PANEL_SKILL_LOG names a file; then a line of JSON is appended to it. Failures are ignored: logging must
never break the job. Standard library only.
"""
import json
import os
import sys
import time


def record(script, **info):
    try:
        path = os.environ.get("PANEL_SKILL_LOG")
        if not path:
            return
        rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "script": os.path.basename(script), "args": sys.argv[1:]}
        rec.update(info)
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass
