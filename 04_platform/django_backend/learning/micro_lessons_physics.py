"""
Physics micro-lessons (AQA GCSE Physics 8463). One for each of the seven topics (Energy, Electricity, Particle model,
Atomic structure, Forces, Waves, Magnetism). The format is described in micro_lessons.py.

These need a teacher's read before launch. The titles must match the lesson titles exactly.
"""

_CHECK = {"type": "check", "title": "Check yourself", "count": 3}

MICRO = {
    ("physics", "1.1 - Energy Stores & Systems"): {
        "title": "Energy stores in two minutes",
        "steps": [
            {"type": "text", "title": "Energy is stored, then transferred", "body": [
                "A system is an object, or a group of objects. Energy is kept in energy stores.",
                "When something changes, energy is transferred from one store to another.",
                "Energy cannot be created or destroyed. It is transferred usefully, stored, or dissipated (spread out).",
            ]},
            {"type": "compare", "title": "The eight energy stores",
             "head": ["Store", "Example"],
             "rows": [
                 ["Kinetic", "A moving car"],
                 ["Gravitational potential", "A book on a shelf"],
                 ["Elastic potential", "A stretched spring"],
                 ["Thermal", "A hot cup of tea"],
                 ["Chemical", "Food and fuels"],
                 ["Magnetic", "Two magnets held apart"],
                 ["Electrostatic", "A charged balloon"],
                 ["Nuclear", "The nucleus of a uranium atom"],
             ]},
            {"type": "compare", "title": "Four ways to transfer energy",
             "head": ["Pathway", "Example"],
             "rows": [
                 ["Mechanically", "A force moves an object"],
                 ["Electrically", "A current flows"],
                 ["By heating", "Energy moves from hot to cold"],
                 ["By radiation", "Light or sound waves"],
             ],
             "tip": "Exam tip: say which store the energy goes from and which store it goes to."},
            _CHECK,
        ],
    },
    ("physics", "2.2 - V = IR Equation & I-V Graphs"): {
        "title": "V = IR in two minutes",
        "steps": [
            {"type": "text", "title": "Voltage, current and resistance", "body": [
                "Potential difference (voltage) pushes the current round the circuit. Resistance makes it harder for the current to flow.",
                "The equation that links them is V = I × R.",
                "A bigger resistance means a smaller current, for the same potential difference.",
            ]},
            {"type": "compare", "title": "Quantities, symbols and units",
             "head": ["Quantity", "Symbol", "Unit", "How to find it"],
             "rows": [
                 ["Potential difference", "V", "volt (V)", "Voltmeter, in parallel"],
                 ["Current", "I", "ampere (A)", "Ammeter, in series"],
                 ["Resistance", "R", "ohm (Ω)", "Work out V ÷ I"],
             ]},
            {"type": "worked", "title": "Find the current",
             "problem": "A 12 V cell is connected to a 4 Ω resistor. What current flows?",
             "lines": [
                 {"do": "Write the equation: V = I × R.", "why": "It links the three quantities."},
                 {"do": "Rearrange to find the current: I = V ÷ R.", "why": "Divide both sides by R."},
                 {"do": "Substitute: I = 12 ÷ 4.", "why": "Put in the numbers with the right units."},
             ],
             "answer": "3 A"},
            _CHECK,
        ],
    },
    ("physics", "3.1 - Particle Model & States of Matter"): {
        "title": "States of matter in two minutes",
        "steps": [
            {"type": "text", "title": "The particle model", "body": [
                "Everything is made of tiny particles. The particle model uses particles as small solid spheres.",
                "How they are arranged and how they move explains the properties of solids, liquids and gases.",
                "A change of state is a physical change. The particles stay the same and the mass stays the same.",
            ]},
            {"type": "compare", "title": "Solid, liquid and gas",
             "head": ["", "Solid", "Liquid", "Gas"],
             "rows": [
                 ["Arrangement", "Regular pattern, close together", "Random, close together", "Random, far apart"],
                 ["Movement", "Vibrate in place", "Move past each other", "Move quickly in all directions"],
                 ["Forces between particles", "Strong", "Weaker", "Very weak"],
                 ["Density", "High", "High", "Low"],
             ],
             "tip": "Exam tip: when a substance melts or boils, the particles gain energy. They are not changed."},
            _CHECK,
        ],
    },
    ("physics", "4.3 - Alpha, Beta & Gamma Radiation"): {
        "title": "Types of radiation in two minutes",
        "steps": [
            {"type": "text", "title": "Radiation from unstable nuclei", "body": [
                "Some nuclei are unstable. They give out radiation to become more stable. This is radioactive decay.",
                "It is random: you cannot say when a particular nucleus will decay.",
                "Radiation is ionising. It can knock electrons off atoms, which makes it harmful to living cells.",
            ]},
            {"type": "compare", "title": "Alpha, beta and gamma",
             "head": ["", "What it is", "Ionising", "Stopped by"],
             "rows": [
                 ["Alpha (α)", "2 protons and 2 neutrons, a helium nucleus", "Strongest", "Paper"],
                 ["Beta (β)", "A fast electron from the nucleus", "Medium", "A few mm of aluminium"],
                 ["Gamma (γ)", "An electromagnetic wave", "Weakest", "Thick lead or concrete"],
             ],
             "tip": "Exam tip: the more ionising the radiation, the less it penetrates."},
            _CHECK,
        ],
    },
    ("physics", "5.17 - Newton's 1st & 2nd Laws"): {
        "title": "Newton's laws in two minutes",
        "steps": [
            {"type": "text", "title": "Force and motion", "body": [
                "First law: if the resultant force on an object is zero, it stays still, or keeps moving at a steady speed in a straight line.",
                "Second law: the acceleration of an object is proportional to the resultant force, and inversely proportional to its mass.",
                "That gives F = m × a. Force is in newtons (N), mass in kilograms (kg), acceleration in metres per second squared (m/s²).",
            ]},
            {"type": "worked", "title": "Find the acceleration",
             "problem": "A car of mass 1200 kg has a driving force of 5000 N and drag of 1400 N. What is its acceleration?",
             "lines": [
                 {"do": "Find the resultant force: 5000 − 1400 = 3600 N.", "why": "The forces act in opposite directions, so subtract."},
                 {"do": "Write F = m × a and rearrange: a = F ÷ m.", "why": "Divide both sides by the mass."},
                 {"do": "Substitute: a = 3600 ÷ 1200.", "why": "Use the resultant force, not just the driving force."},
             ],
             "answer": "3 m/s²"},
            _CHECK,
        ],
    },
    ("physics", "6.1 - Longitudinal & Transverse Waves"): {
        "title": "Waves in two minutes",
        "steps": [
            {"type": "text", "title": "Waves transfer energy", "body": [
                "Waves transfer energy and information from place to place. They do not transfer matter.",
                "In a transverse wave, the oscillations are at right angles to the direction the wave travels. Light and ripples on water are transverse.",
                "In a longitudinal wave, the oscillations are parallel to the direction of travel. Sound is longitudinal.",
            ]},
            {"type": "compare", "title": "Describing a wave",
             "head": ["Word", "Meaning", "Unit"],
             "rows": [
                 ["Amplitude", "Maximum height from the rest position", "m"],
                 ["Wavelength", "Distance from one point on a wave to the same point on the next", "m"],
                 ["Frequency", "Number of waves passing a point each second", "hertz (Hz)"],
                 ["Period", "Time for one wave. T = 1 ÷ f", "s"],
             ]},
            {"type": "worked", "title": "Wave speed",
             "problem": "A water wave has a frequency of 2 Hz and a wavelength of 1.5 m. What is its speed?",
             "lines": [
                 {"do": "Write the equation: wave speed = frequency × wavelength.", "why": "v = f × λ."},
                 {"do": "Substitute: v = 2 × 1.5.", "why": "Frequency in Hz, wavelength in m."},
                 {"do": "Work out the answer and give the unit: metres per second.", "why": "Hz × m gives m/s."},
             ],
             "answer": "3 m/s"},
            _CHECK,
        ],
    },
    ("physics", "7.1 - Magnets"): {
        "title": "Magnets in two minutes",
        "steps": [
            {"type": "text", "title": "Poles and fields", "body": [
                "A magnet has two poles, north and south. The force is strongest at the poles.",
                "Like poles repel. Unlike poles attract.",
                "A magnetic field is the region around a magnet where another magnet, or a magnetic material, feels a force.",
                "Field lines show its direction: from the north pole to the south pole. The closer the lines, the stronger the field.",
            ]},
            {"type": "compare", "title": "Permanent and induced magnets",
             "head": ["", "Permanent magnet", "Induced magnet"],
             "rows": [
                 ["Magnetic", "Always", "Only while in another magnetic field"],
                 ["Force on another magnet", "Attracts or repels", "Always attracts"],
                 ["When removed from the field", "Stays magnetic", "Loses most or all of its magnetism"],
                 ["Examples", "Bar magnet", "Iron or steel paper clip near a magnet"],
             ],
             "tip": "Exam tip: only iron, steel, cobalt and nickel are magnetic materials."},
            _CHECK,
        ],
    },
}
