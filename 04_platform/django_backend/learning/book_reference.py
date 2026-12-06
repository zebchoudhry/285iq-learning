"""
Where a topic sits in the AQA GCSE specification, so a student can find it in whichever textbook they use.

Every GCSE book is laid out to follow its exam board's specification, so the section number and name are the
common language between 285IQ and any book. We point at the section; we never copy a book's content or page
numbers (those differ by publisher and edition). Other boards use very similar chapter names.
Keyed by (subject name, topic name) as they are in the database.
"""

SPEC_CODES = {"biology": "8461", "chemistry": "8462", "physics": "8463", "mathematics": "8300"}

SECTIONS = {
    ("biology", "Cell Biology"): ("4.1", "Cell biology"),
    ("biology", "Organisation"): ("4.2", "Organisation"),
    ("biology", "Infection & Response"): ("4.3", "Infection and response"),
    ("biology", "Bioenergetics"): ("4.4", "Bioenergetics"),
    ("biology", "Homeostasis"): ("4.5", "Homeostasis and response"),
    ("biology", "Inheritance & Evolution"): ("4.6", "Inheritance, variation and evolution"),
    ("biology", "Ecology"): ("4.7", "Ecology"),
    ("chemistry", "Atomic Structure"): ("4.1", "Atomic structure and the periodic table"),
    ("chemistry", "Bonding"): ("4.2", "Bonding, structure and the properties of matter"),
    ("chemistry", "Quantitative Chemistry"): ("4.3", "Quantitative chemistry"),
    ("chemistry", "Chemical Changes"): ("4.4", "Chemical changes"),
    ("chemistry", "Energy Changes"): ("4.5", "Energy changes"),
    ("chemistry", "Rates & Equilibrium"): ("4.6", "The rate and extent of chemical change"),
    ("chemistry", "Organic Chemistry"): ("4.7", "Organic chemistry"),
    ("physics", "Energy"): ("4.1", "Energy"),
    ("physics", "Electricity"): ("4.2", "Electricity"),
    ("physics", "Particle Model"): ("4.3", "Particle model of matter"),
    ("physics", "Atomic Structure"): ("4.4", "Atomic structure"),
    ("physics", "Forces"): ("4.5", "Forces"),
    ("physics", "Waves"): ("4.6", "Waves"),
    ("physics", "Magnetism & Electromagnetism"): ("4.7", "Magnetism and electromagnetism"),
    # Maths specifications are organised by strand, not numbered sections.
    ("mathematics", "Numbers"): ("", "Number"),
    ("mathematics", "Algebra"): ("", "Algebra"),
    ("mathematics", "Graphs"): ("", "Algebra (graphs)"),
    ("mathematics", "Ratio, Proportion & Rates of Changes"): ("", "Ratio, proportion and rates of change"),
    ("mathematics", "Geometry & Measures"): ("", "Geometry and measures"),
    ("mathematics", "Pythagoras & Trigonometry"): ("", "Geometry and measures"),
    ("mathematics", "Probability & Statistics"): ("", "Probability and Statistics"),
}


def spec_for(lesson):
    """{'board','spec','code','title','text'} for the lesson's topic, or None if the topic is not mapped."""
    subject = lesson.topic.subject.name.lower()
    hit = SECTIONS.get((subject, lesson.topic.name))
    if hit is None:
        return None
    code, title = hit
    spec = SPEC_CODES[subject]
    where = f"section {code}, {title}" if code else f"the {title} strand"
    return {"board": "AQA", "spec": spec, "code": code, "title": title,
            "text": f"In your book, look for {title}. AQA GCSE {spec}: {where}."}
