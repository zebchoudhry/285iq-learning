"""
Chemistry micro-lessons (AQA GCSE Chemistry 8462). One for each of the seven topics.
The format is described in micro_lessons.py.

These need a teacher's read before launch. The titles must match the lesson titles exactly.
"""

_CHECK = {"type": "check", "title": "Check yourself", "count": 3}

MICRO = {
    # ------------------------------------------------------------------ Atomic structure and the periodic table
    ("chemistry", "1.8 - Electronic Structure"): {
        "title": "Electronic structure in two minutes",
        "steps": [
            {"type": "text", "title": "Electrons sit in shells", "body": [
                "Electrons are arranged in energy levels, also called shells, around the nucleus.",
                "The shell closest to the nucleus fills first. It holds 2 electrons.",
                "The second shell holds up to 8 electrons, and so does the third shell (for the first 20 elements).",
                "You write it as numbers, such as 2,8,1.",
            ]},
            {"type": "worked", "title": "Sodium has 11 electrons",
             "problem": "Write the electronic structure of sodium, which has atomic number 11.",
             "lines": [
                 {"do": "An atom has the same number of electrons as protons, so sodium has 11 electrons.", "why": "The atomic number is the number of protons. An atom has no overall charge."},
                 {"do": "Put 2 in the first shell. 9 are left.", "why": "The first shell fills first and holds only 2."},
                 {"do": "Put 8 in the second shell. 1 is left.", "why": "The second shell holds up to 8."},
                 {"do": "Put the last 1 in the third shell.", "why": "Every electron has now been placed."},
             ],
             "answer": "2,8,1"},
            {"type": "compare", "title": "Reading the structure",
             "head": ["Element", "Atomic number", "Electronic structure", "Group"],
             "rows": [
                 ["Lithium", "3", "2,1", "1"],
                 ["Carbon", "6", "2,4", "4"],
                 ["Oxygen", "8", "2,6", "6"],
                 ["Chlorine", "17", "2,8,7", "7"],
                 ["Neon", "10", "2,8", "0"],
             ],
             "tip": "Exam tip: the number of electrons in the outer shell is the group number. The number of shells is the period."},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Bonding, structure and the properties of matter
    ("chemistry", "2.2 - Ionic Bonding"): {
        "title": "Ionic bonding in two minutes",
        "steps": [
            {"type": "text", "title": "Metals give, non-metals take", "body": [
                "Ionic bonding happens between a metal and a non-metal.",
                "The metal atom loses its outer electrons and becomes a positive ion.",
                "The non-metal atom gains those electrons and becomes a negative ion.",
                "The oppositely charged ions attract each other. That strong force is the ionic bond.",
            ]},
            {"type": "worked", "title": "Sodium chloride",
             "problem": "Describe how sodium (2,8,1) and chlorine (2,8,7) form sodium chloride.",
             "lines": [
                 {"do": "Sodium has 1 electron in its outer shell, so it loses 1 electron.", "why": "Losing 1 electron leaves a full outer shell, 2,8."},
                 {"do": "The sodium atom becomes a sodium ion, Na+.", "why": "It has lost a negative charge, so it is now positive."},
                 {"do": "Chlorine has 7 electrons in its outer shell, so it gains 1 electron.", "why": "Gaining 1 electron gives a full outer shell, 2,8,8."},
                 {"do": "The chlorine atom becomes a chloride ion, Cl−.", "why": "It has gained a negative charge."},
                 {"do": "The Na+ and Cl− ions attract each other.", "why": "Opposite charges attract. This is the ionic bond."},
             ],
             "answer": "Sodium transfers one electron to chlorine, forming Na+ and Cl− ions."},
            {"type": "compare", "title": "Common ions",
             "head": ["Group", "Ion formed", "Charge", "Example"],
             "rows": [
                 ["1", "Loses 1 electron", "1+", "Na+"],
                 ["2", "Loses 2 electrons", "2+", "Mg2+"],
                 ["6", "Gains 2 electrons", "2−", "O2−"],
                 ["7", "Gains 1 electron", "1−", "Cl−"],
             ],
             "tip": "Exam tip: ionic bonding is the transfer of electrons. Covalent bonding is the sharing of electrons."},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Quantitative chemistry
    ("chemistry", "3.2 - Moles & Mass"): {
        "title": "Moles and mass in two minutes",
        "steps": [
            {"type": "text", "title": "What is a mole?", "body": [
                "A mole is a fixed number of particles: 6.02 × 10²³. This is the Avogadro constant.",
                "The relative formula mass, Mr, in grams is one mole of that substance.",
                "So 1 mole of carbon dioxide, CO2, has a mass of 44 g.",
                "One equation links the three quantities: number of moles = mass (g) ÷ Mr.",
            ]},
            {"type": "worked", "title": "Mass to moles",
             "problem": "How many moles are there in 88 g of carbon dioxide, CO2? (Ar: C = 12, O = 16)",
             "lines": [
                 {"do": "Work out Mr: 12 + (2 × 16) = 44.", "why": "Add up the relative atomic masses in the formula."},
                 {"do": "Write the equation: moles = mass ÷ Mr.", "why": "Mass is in grams, so the answer is in moles."},
                 {"do": "Substitute: moles = 88 ÷ 44.", "why": "Put the numbers in the right places."},
             ],
             "answer": "2 moles"},
            {"type": "worked", "title": "Moles to mass",
             "problem": "What is the mass of 0.25 moles of calcium carbonate, CaCO3? (Ar: Ca = 40, C = 12, O = 16)",
             "lines": [
                 {"do": "Work out Mr: 40 + 12 + (3 × 16) = 100.", "why": "Add up the relative atomic masses in the formula."},
                 {"do": "Rearrange: mass = moles × Mr.", "why": "The same equation, rearranged to find the mass."},
                 {"do": "Substitute: mass = 0.25 × 100.", "why": "Put the numbers in the right places."},
             ],
             "answer": "25 g"},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Chemical changes
    ("chemistry", "4.1 - Acids & Bases"): {
        "title": "Acids and bases in two minutes",
        "steps": [
            {"type": "text", "title": "Acid, base, alkali", "body": [
                "Acids produce hydrogen ions, H+, in water. Alkalis produce hydroxide ions, OH−.",
                "A base is any substance that neutralises an acid. An alkali is a base that dissolves in water.",
                "The pH scale runs from 0 to 14. Below 7 is acidic, 7 is neutral, above 7 is alkaline.",
                "Universal indicator changes colour with pH, so it shows how acidic or alkaline a solution is.",
            ]},
            {"type": "compare", "title": "Naming the salt",
             "head": ["Acid", "Salt ending", "Example salt"],
             "rows": [
                 ["Hydrochloric acid, HCl", "chloride", "Sodium chloride"],
                 ["Sulfuric acid, H2SO4", "sulfate", "Copper sulfate"],
                 ["Nitric acid, HNO3", "nitrate", "Magnesium nitrate"],
             ],
             "tip": "Exam tip: the first part of the salt's name comes from the metal in the base or carbonate."},
            {"type": "worked", "title": "Acid plus metal oxide",
             "problem": "Write the balanced equation for magnesium oxide reacting with sulfuric acid.",
             "lines": [
                 {"do": "Write the pattern: acid + metal oxide → salt + water.", "why": "Metal oxides are bases, so they neutralise acids."},
                 {"do": "Name the salt: magnesium sulfate.", "why": "Magnesium from the oxide, sulfate from sulfuric acid."},
                 {"do": "Write the formulae: MgO + H2SO4 → MgSO4 + H2O", "why": "Mg2+ and SO4 2− balance, so the salt is MgSO4."},
                 {"do": "Check the atoms on each side.", "why": "Mg 1, S 1, O 5, H 2 on both sides, so it is already balanced."},
             ],
             "answer": "MgO + H2SO4 → MgSO4 + H2O"},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Energy changes
    ("chemistry", "5.1 - Exothermic & Endothermic Reactions"): {
        "title": "Exothermic and endothermic in two minutes",
        "steps": [
            {"type": "text", "title": "Energy is conserved", "body": [
                "Energy is never created or destroyed in a reaction. It is transferred between the reacting chemicals and the surroundings.",
                "In an exothermic reaction, energy is transferred to the surroundings. The temperature of the surroundings rises.",
                "In an endothermic reaction, energy is taken in from the surroundings. The temperature of the surroundings falls.",
            ]},
            {"type": "compare", "title": "Exothermic or endothermic?",
             "head": ["", "Exothermic", "Endothermic"],
             "rows": [
                 ["Energy", "Given out to the surroundings", "Taken in from the surroundings"],
                 ["Temperature of surroundings", "Goes up", "Goes down"],
                 ["Examples", "Combustion, neutralisation, many oxidation reactions", "Thermal decomposition, citric acid with sodium hydrogencarbonate"],
                 ["Uses", "Hand warmers, self-heating cans", "Sports injury cold packs"],
             ],
             "tip": "Exam tip: exo is like exit. Energy exits to the surroundings."},
            {"type": "worked", "title": "Read the thermometer",
             "problem": "Two chemicals are mixed in a beaker. The temperature rises from 20 °C to 35 °C. What type of reaction is it?",
             "lines": [
                 {"do": "Find the change in temperature: 35 − 20 = 15 °C rise.", "why": "The surroundings (the solution) got hotter."},
                 {"do": "Decide where the energy went.", "why": "The surroundings gained energy, so it came from the reaction."},
                 {"do": "Name the reaction type.", "why": "Energy transferred to the surroundings means exothermic."},
             ],
             "answer": "Exothermic"},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ The rate and extent of chemical change
    ("chemistry", "6.2 - Factors Affecting Rates of Reaction & Collision Theory"): {
        "title": "Rates of reaction in two minutes",
        "steps": [
            {"type": "text", "title": "Collision theory", "body": [
                "A reaction can only happen when particles collide with enough energy.",
                "The minimum energy needed is the activation energy.",
                "The rate of reaction depends on how often particles collide, and how many collisions are successful.",
            ]},
            {"type": "compare", "title": "Four ways to speed up a reaction",
             "head": ["Change", "Why the rate increases"],
             "rows": [
                 ["Higher temperature", "Particles move faster, so collide more often and with more energy"],
                 ["Higher concentration or pressure", "More particles in the same space, so more frequent collisions"],
                 ["Larger surface area", "More particles exposed, so more frequent collisions"],
                 ["Catalyst", "Gives an alternative pathway with a lower activation energy"],
             ],
             "tip": "Exam tip: always say collisions. Say frequent, or say more energy. Never just say the particles move more."},
            {"type": "worked", "title": "Why temperature matters",
             "problem": "Explain why increasing the temperature increases the rate of reaction.",
             "lines": [
                 {"do": "The particles move faster.", "why": "Heating gives them more kinetic energy."},
                 {"do": "They collide more frequently.", "why": "Faster particles meet more often."},
                 {"do": "More of the collisions have at least the activation energy.", "why": "The particles hit harder."},
                 {"do": "So there are more successful collisions in each second.", "why": "More collisions that react means a faster rate."},
             ],
             "answer": "More frequent collisions, and more of them with enough energy to react."},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Organic chemistry
    ("chemistry", "7.1 - Hydrocarbons"): {
        "title": "Hydrocarbons in two minutes",
        "steps": [
            {"type": "text", "title": "Only hydrogen and carbon", "body": [
                "Hydrocarbons are compounds that contain hydrogen and carbon atoms only.",
                "Crude oil is a mixture of many hydrocarbons. Most of them are alkanes.",
                "Alkanes are saturated: every carbon–carbon bond is a single covalent bond.",
                "Alkanes have the general formula CnH2n+2.",
            ]},
            {"type": "compare", "title": "The first four alkanes",
             "head": ["Name", "Carbon atoms", "Formula"],
             "rows": [
                 ["Methane", "1", "CH4"],
                 ["Ethane", "2", "C2H6"],
                 ["Propane", "3", "C3H8"],
                 ["Butane", "4", "C4H10"],
             ],
             "tip": "Exam tip: learn the order of the names, meth–eth–prop–but, and use the formula to check."},
            {"type": "worked", "title": "Use the general formula",
             "problem": "Pentane is an alkane with 5 carbon atoms. What is its molecular formula?",
             "lines": [
                 {"do": "Write the general formula: CnH2n+2.", "why": "It works for every alkane."},
                 {"do": "Put n = 5 for the carbon atoms: C5.", "why": "n is the number of carbon atoms."},
                 {"do": "Work out the hydrogen atoms: 2 × 5 + 2 = 12.", "why": "Double the carbons, then add 2."},
             ],
             "answer": "C5H12"},
            _CHECK,
        ],
    },
}
