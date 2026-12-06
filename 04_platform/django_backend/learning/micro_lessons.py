"""
Micro-lessons: a short, interactive version of a lesson (about two minutes) that sits beside the
full lesson. Each one is a few steps: read, tap the parts of a diagram, compare, then answer three
real questions from the lesson's question bank.

To add one: add an entry to MICRO keyed by (subject name, exact lesson title). Step types:

  text     {"title", "body": [paragraphs]}
  explore  {"title", "intro", "diagram": key from games.DIAGRAMS, "parts": {part name: what it does}}
           (part names must be names of that diagram's zones, so the picture and the quiz game agree)
  compare  {"title", "head": [column titles], "rows": [[...]], "tip"}
  worked   {"title", "problem", "lines": [{"do", "why"}], "answer"}  (revealed one line at a time)
  check    {"title", "count": number of questions to ask}

Nothing here touches the database, so a mistake in this file cannot damage live data.
"""
from typing import Optional

from learning.services import games

MICRO = {
    ("biology", "1.1 - Cell Structure"): {
        "title": "Cell structure in two minutes",
        "steps": [
            {
                "type": "text",
                "title": "Every living thing is made of cells",
                "body": [
                    "Cells are the smallest units of life. Most are far too small to see without a microscope.",
                    "Animal and plant cells are eukaryotic: their DNA is kept inside a nucleus.",
                    "Bacterial cells are prokaryotic: their DNA floats free, with no nucleus.",
                    "You will explore all three, compare them, then check what stuck.",
                ],
            },
            {
                "type": "explore",
                "title": "Inside an animal cell",
                "intro": "Tap each numbered dot to see what that part does.",
                "diagram": "animal",
                "parts": {
                    "nucleus": "Contains the DNA, which carries the instructions that control what the cell does.",
                    "cell membrane": "A thin layer around the cell. It controls which substances go in and out.",
                    "cytoplasm": "A jelly-like liquid where most of the cell's chemical reactions happen.",
                    "mitochondrion": "Where aerobic respiration happens, releasing energy for the cell. (More than one are mitochondria.)",
                    "ribosome": "Where proteins are made, by joining amino acids in the right order.",
                },
            },
            {
                "type": "explore",
                "title": "What a plant cell adds",
                "intro": "A plant cell has everything an animal cell has, plus these three. Tap each dot.",
                "diagram": "plant",
                "parts": {
                    "cell wall": "A rigid layer of cellulose outside the membrane. It strengthens the cell and supports the plant.",
                    "chloroplast": "Contains chlorophyll, which absorbs light for photosynthesis. Found in the green parts of a plant.",
                    "permanent vacuole": "Filled with cell sap. It keeps the cell firm by pushing against the cell wall.",
                },
            },
            {
                "type": "explore",
                "title": "A bacterial cell is different",
                "intro": "Bacteria are much smaller and have no nucleus. Tap each dot.",
                "diagram": "bacterium",
                "parts": {
                    "circular DNA": "A single loop of DNA floating in the cytoplasm. There is no nucleus to keep it in.",
                    "plasmid": "A small extra ring of DNA. Plasmids can carry useful genes, such as ones for antibiotic resistance.",
                    "flagellum": "A whip-like tail that spins to move the cell along.",
                    "cell wall": "Gives the cell its shape and protects it.",
                },
            },
            {
                "type": "compare",
                "title": "Compare the three",
                "head": ["", "Animal cell", "Plant cell", "Bacterial cell"],
                "rows": [
                    ["Nucleus", "Yes", "Yes", "No"],
                    ["DNA", "In the nucleus", "In the nucleus", "A loop, plus plasmids"],
                    ["Cell wall", "No", "Yes (cellulose)", "Yes"],
                    ["Chloroplasts", "No", "Yes", "No"],
                    ["Permanent vacuole", "No", "Yes", "No"],
                    ["Mitochondria", "Yes", "Yes", "No"],
                    ["Ribosomes", "Yes", "Yes", "Yes"],
                ],
                "tip": "Exam tip: if asked what is different about a bacterial cell, say it has no nucleus.",
            },
            {"type": "check", "title": "Check yourself", "count": 3},
        ],
        "after": {"game": "label-the-cell", "game_title": "Label the Cell"},
    },
}


from . import micro_lessons_biology, micro_lessons_chemistry, micro_lessons_maths, micro_lessons_physics  # noqa: E402  (one module per subject keeps each file reviewable)

MICRO.update(micro_lessons_biology.MICRO)
MICRO.update(micro_lessons_chemistry.MICRO)
MICRO.update(micro_lessons_physics.MICRO)
MICRO.update(micro_lessons_maths.MICRO)

from . import book_reference, lesson_diagrams, lesson_diagrams_pm  # noqa: E402

DIAGRAMS = {**lesson_diagrams.STEPS, **lesson_diagrams_pm.STEPS}
for _k, _d in DIAGRAMS.items():  # a diagram goes straight after the opening text step
    MICRO[_k]["steps"].insert(1, _d)


def _key(lesson):
    return (lesson.topic.subject.name.strip().lower(), lesson.title)


def has_micro(lesson) -> bool:
    return _key(lesson) in MICRO


def url_for(lesson) -> Optional[str]:
    return f"/learn/{lesson.id}/" if has_micro(lesson) else None


def diagram_shapes_svg(key: str) -> str:
    """The cell picture on its own: no boxes or lines, the page adds tappable dots on top."""
    return f'<svg viewBox="0 0 480 320" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">{games.DIAGRAMS[key]["shapes"]}</svg>'


def build_micro(lesson) -> Optional[dict]:
    spec = MICRO.get(_key(lesson))
    if spec is None:
        return None
    steps = []
    for step in spec["steps"]:
        step = dict(step)
        if step["type"] == "explore":
            diagram = games.DIAGRAMS[step["diagram"]]
            at = {z[1]: (z[2], z[3]) for z in diagram["zones"]}
            step["svg"] = diagram_shapes_svg(step["diagram"])
            step["dots"] = [
                {"n": n, "name": name, "x": at[name][0], "y": at[name][1], "job": job}
                for n, (name, job) in enumerate(step.pop("parts").items(), 1)
            ]
            step["alt"] = diagram["title"]
        if step["type"] == "diagram":
            stages = step.pop("stages")
            step["svg"] = lesson_diagrams.compose(stages, step["alt"])
            step["says"] = [st["say"] for st in stages]
        steps.append(step)
    after = dict(spec.get("after") or {})
    return {
        "lesson_id": lesson.id, "lesson_title": lesson.title, "title": spec["title"], "steps": steps,
        "after": after, "spec_ref": book_reference.spec_for(lesson), "back_url": f"/lessons/?subject={lesson.topic.subject_id}",
    }
