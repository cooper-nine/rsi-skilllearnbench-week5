"""Build a bounded, model-authored sequential graph for benchmark tasks."""
import hashlib
import re

PILOT = "earthquake-plate-calculation-5"
SKILL = "geospatial-analysis"
PLAN_RULE = (
    "Design a sequential workflow for this task using the supplied reference Skill. "
    "Choose two to six stages. Return an object with a stages array. Each stage must "
    "have id, skill, output, and guidance string fields, plus input as a string or list of strings. Use unique lowercase "
    "identifiers of at most 64 characters with letters, digits, hyphens or underscores, and one of the supplied skill names. Each stage receives original files and "
    "the previous stage's JSON checkpoint. The last stage must write the requested "
    "answer file and print a JSON checkpoint. Do not assume checkpoint names are files. "
    "Treat the task objective as primary if a field description conflicts with it. "
    "Do not sort or select by a measurement when the main objective specifies a different selection criterion. State the selection criterion from the objective explicitly in the relevant stage. "
    "Before planning, read the task objective literally: if it identifies a highest-magnitude earthquake, select by magnitude and then measure that event. Do not replace the entity selection with a maximum of the output distance. "
    "Describe operations, not answers or code."
)


def compile_plan(plan, skills):
    stages = plan.get("stages") if isinstance(plan, dict) else None
    if not isinstance(stages, list) or not 2 <= len(stages) <= 6:
        raise ValueError("Expected two to six stages")
    nodes = []
    seen = set()
    for number, stage in enumerate(stages, 1):
        fields = {"id", "skill", "input", "output", "guidance"}
        if not isinstance(stage, dict) or stage.keys() != fields:
            raise ValueError(f"Stage {number}: expected {', '.join(sorted(fields))}")
        stage_input = stage["input"]
        if isinstance(stage_input, list) and stage_input and all(
            isinstance(item, str) and item.strip() for item in stage_input
        ):
            stage_input = "\n".join(stage_input)
        stage = dict(stage, input=stage_input)
        for field, value in stage.items():
            if not isinstance(value, str) or not value.strip() or len(value) > (6000 if field == 'input' else 1500):
                raise ValueError(f"Stage {number}: invalid {field}")
        name = stage["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", name):
            raise ValueError(f"Stage {number}: invalid id {name!r}")
        name = name.replace("-", "_")
        if name in seen:
            raise ValueError(f"Stage {number}: repeated id {name!r}")
        if stage["skill"] not in skills:
            raise ValueError(f"Stage {number}: unknown Skill {stage['skill']!r}")
        skill_text = skills[stage["skill"]]
        digest = hashlib.sha256(skill_text.encode("utf8")).hexdigest()
        seen.add(name)
        nodes.append(dict(stage, id=f"llm_{name}", text=skill_text, sourceSha256=digest))
    return {
        "origin": "llm",
        "entry": nodes[0]["id"],
        "nodes": nodes,
        "edges": [{"from": a["id"], "to": b["id"], "on": "complete"}
                  for a, b in zip(nodes, nodes[1:])],
        "retry": {"limitPerNode": 1},
    }
