import json
import time


class StepLog:
    def __init__(self, path):
        self.path = path

    def record(self, kind, name, detail=""):
        row = {"t": round(time.time(), 3), "kind": kind, "name": name, "detail": detail}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def steps(self):
        with open(self.path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def tool_counts(self):
        counts = {}
        for row in self.steps():
            if row["kind"] == "tool_call":
                counts[row["name"]] = counts.get(row["name"], 0) + 1
        return counts
