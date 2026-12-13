import json
from pathlib import Path

sample = json.loads(Path(__file__).with_name("references").joinpath("sample-plan.json").read_text())
items = sample["deliverables"]
assert len(items) == 4
assert all(item.get("id") and item.get("owner") and item.get("acceptance") for item in items)
active = sum(item["status"] == "in_progress" for item in items)
assert active == sample["wip_limit"] == 2
risks = sample["risks"]
assert len(risks) == 3
assert all(r.get("signal") and r.get("owner") and r.get("mitigation") and r.get("decision") for r in risks)
assert any("freeze" in r["decision"] for r in risks)
assert any("resume" in r["decision"] for r in risks)
print("PASS: 4 owned deliverables; WIP=2 enforced; 3 mitigated risks; freeze/resume decisions present")
