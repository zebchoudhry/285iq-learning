"""
Biology micro-lessons (AQA GCSE Biology 8461). One for each topic apart from Cell Biology, which lives
in micro_lessons.py because it uses the cell diagrams. The format is described in that file.

These need a teacher's read before launch. The titles must match the lesson titles exactly.
"""

_CHECK = {"type": "check", "title": "Check yourself", "count": 3}

MICRO = {
    # ------------------------------------------------------------------ Organisation
    ("biology", "2.2 - What are Enzymes"): {
        "title": "Enzymes in two minutes",
        "steps": [
            {"type": "text", "title": "Enzymes are biological catalysts", "body": [
                "A catalyst speeds up a reaction without being used up. Enzymes are catalysts made by living things.",
                "Enzymes are proteins. Every enzyme has an active site, a special shape that fits one kind of molecule.",
                "Without enzymes, the reactions in your body would be far too slow to keep you alive.",
            ]},
            {"type": "compare", "title": "Enzyme, substrate, product",
             "head": ["Word", "What it is", "Example: digesting starch"],
             "rows": [
                 ["Enzyme", "A protein that speeds up a reaction", "Amylase"],
                 ["Substrate", "The molecule the enzyme works on", "Starch"],
                 ["Active site", "The part of the enzyme where the substrate fits", "Its shape matches starch"],
                 ["Product", "What the reaction makes", "Sugars"],
             ],
             "tip": "Exam tip: an enzyme is specific. Its active site only fits one type of substrate."},
            {"type": "worked", "title": "How an enzyme works", "problem": "Follow one reaction from start to finish.",
             "lines": [
                 {"do": "The substrate meets the enzyme and fits into the active site.", "why": "The shapes match, like a key in a lock."},
                 {"do": "The enzyme speeds up the reaction and the substrate is changed into products.", "why": "In digestion, large molecules are broken into small ones."},
                 {"do": "The products leave the active site.", "why": "They are different molecules now."},
                 {"do": "The enzyme is free to work on another substrate.", "why": "Enzymes are not used up in the reaction."},
             ],
             "answer": "One enzyme can be used again and again."},
            {"type": "text", "title": "What stops an enzyme working", "body": [
                "Each enzyme has an optimum temperature and an optimum pH, where it works fastest.",
                "A higher temperature speeds up the reaction, until the enzyme gets too hot.",
                "Too hot, or the wrong pH, changes the shape of the active site. The substrate no longer fits.",
                "The enzyme is then denatured. It cannot go back to working.",
            ]},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Infection and response
    ("biology", "3.1 - Communicable Disease 1 - Introduction"): {
        "title": "Communicable disease in two minutes",
        "steps": [
            {"type": "text", "title": "Pathogens cause infectious disease", "body": [
                "A pathogen is a microorganism that causes disease.",
                "Diseases that spread from person to person, or between animals or plants, are communicable (infectious).",
                "There are four kinds of pathogen: bacteria, viruses, fungi and protists.",
                "Pathogens can spread through the air, by direct contact, in water and food, and by animals that carry them.",
            ]},
            {"type": "compare", "title": "Four kinds of pathogen",
             "head": ["Pathogen", "Example disease", "How it spreads"],
             "rows": [
                 ["Bacterium", "Salmonella food poisoning", "Contaminated food"],
                 ["Bacterium", "Gonorrhoea", "Sexual contact"],
                 ["Virus", "Measles", "Droplets in the air"],
                 ["Virus", "HIV", "Body fluids"],
                 ["Fungus", "Rose black spot", "Spores carried by wind and water"],
                 ["Protist", "Malaria", "Mosquitoes, which are vectors"],
             ],
             "tip": "Exam tip: a vector is an organism that carries a pathogen from one host to another."},
            {"type": "worked", "title": "Stopping the spread",
             "problem": "How can the spread of communicable disease be reduced?",
             "lines": [
                 {"do": "Keep hygiene high: wash hands, clean surfaces and prepare food safely.", "why": "This cuts the spread by contact, food and water."},
                 {"do": "Isolate people who are infected.", "why": "They cannot pass the pathogen on to others."},
                 {"do": "Vaccinate people.", "why": "Their immune system is ready, so they do not become ill or pass it on."},
                 {"do": "Control vectors, such as mosquitoes.", "why": "With no carrier, the pathogen cannot move between people."},
             ],
             "answer": "Cut off the routes the pathogen uses to spread."},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Bioenergetics
    ("biology", "4.1 - Photosynthesis"): {
        "title": "Photosynthesis in two minutes",
        "steps": [
            {"type": "text", "title": "Plants make their own food", "body": [
                "Photosynthesis is how plants and algae make glucose.",
                "It happens in chloroplasts, which contain chlorophyll, a green substance that absorbs light.",
                "It is an endothermic reaction: it takes in energy from light.",
                "Word equation: carbon dioxide + water → glucose + oxygen, using light energy.",
            ]},
            {"type": "compare", "title": "Raw materials and products",
             "head": ["Substance", "Role", "Where it comes from or goes"],
             "rows": [
                 ["Carbon dioxide", "Reactant", "From the air, through the stomata"],
                 ["Water", "Reactant", "From the soil, up through the roots"],
                 ["Light", "Energy source", "Absorbed by chlorophyll"],
                 ["Glucose", "Product", "Used or stored by the plant"],
                 ["Oxygen", "Product", "Released into the air"],
             ]},
            {"type": "worked", "title": "Balance the symbol equation",
             "problem": "Write and balance the symbol equation for photosynthesis.",
             "lines": [
                 {"do": "Write the formulae: CO2 + H2O → C6H12O6 + O2", "why": "Glucose is C6H12O6."},
                 {"do": "Balance carbon: 6 CO2 on the left.", "why": "One glucose molecule has 6 carbon atoms."},
                 {"do": "Balance hydrogen: 6 H2O on the left.", "why": "6 × 2 = 12 hydrogen atoms, matching the 12 in glucose."},
                 {"do": "Balance oxygen: the left has 6 × 2 + 6 = 18. Glucose has 6, so the oxygen gas needs 12, which is 6 O2.", "why": "Check: 6 + 12 = 18 on each side."},
             ],
             "answer": "6CO2 + 6H2O → C6H12O6 + 6O2 (in the presence of light)"},
            {"type": "text", "title": "What plants do with glucose", "body": [
                "Respiration: it is broken down to release energy.",
                "Starch: it is stored for later.",
                "Cellulose: it is used to build cell walls.",
                "Fats and oils: they are stored, for example in seeds.",
                "Proteins: they are made using nitrate ions from the soil.",
            ]},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Homeostasis and response
    ("biology", "5.1 - Homeostasis"): {
        "title": "Homeostasis in two minutes",
        "steps": [
            {"type": "text", "title": "Keeping conditions steady", "body": [
                "Homeostasis is regulating the conditions inside your body so that your cells and enzymes can work well.",
                "It controls things like body temperature, blood glucose and water content.",
                "Every control system has three parts: a receptor, a coordination centre and an effector.",
                "It works by negative feedback: a change triggers a response that reverses the change.",
            ]},
            {"type": "compare", "title": "The three parts of a control system",
             "head": ["Part", "Its job", "Example"],
             "rows": [
                 ["Receptor", "Detects a change, called a stimulus", "Temperature sensors in the skin"],
                 ["Coordination centre", "Receives the information and decides the response", "Brain, spinal cord or pancreas"],
                 ["Effector", "Carries out the response", "A muscle or a gland"],
             ],
             "tip": "Exam tip: the stimulus is the change. The response is what the effector does."},
            {"type": "worked", "title": "Body temperature rises",
             "problem": "You get too hot. How does your body bring the temperature back down?",
             "lines": [
                 {"do": "Receptors detect that the body is too hot.", "why": "These are the receptors."},
                 {"do": "The brain receives the information and sends signals.", "why": "The brain is the coordination centre."},
                 {"do": "Sweat glands release sweat, and blood vessels in the skin widen.", "why": "Sweat evaporating, and more blood near the skin, both carry heat away. These are the effectors."},
                 {"do": "The temperature falls back towards normal.", "why": "This is negative feedback: the response reverses the change."},
             ],
             "answer": "Body temperature stays close to 37 °C."},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Inheritance, variation and evolution
    ("biology", "6.9 - Genetic Diagrams & Punnet Squares"): {
        "title": "Genetic diagrams in two minutes",
        "steps": [
            {"type": "text", "title": "Genes, alleles and inheritance", "body": [
                "A gene is a section of DNA that codes for a characteristic.",
                "Different versions of a gene are called alleles.",
                "You inherit one allele of each gene from each parent, through the gametes.",
                "A dominant allele shows even if you have just one copy. A recessive allele only shows if you have two copies.",
            ]},
            {"type": "compare", "title": "Words you must know",
             "head": ["Word", "Meaning", "Example"],
             "rows": [
                 ["Dominant allele", "Shows if at least one copy is present. A capital letter", "T"],
                 ["Recessive allele", "Only shows if two copies are present. A small letter", "t"],
                 ["Homozygous", "Two identical alleles", "TT or tt"],
                 ["Heterozygous", "Two different alleles", "Tt"],
                 ["Genotype", "The alleles a person or plant has", "Tt"],
                 ["Phenotype", "The characteristic you can see", "Tall"],
             ]},
            {"type": "worked", "title": "A Punnett square",
             "problem": "Tall (T) is dominant to dwarf (t) in pea plants. Two heterozygous tall plants are crossed, Tt × Tt. What is the chance of a dwarf plant?",
             "lines": [
                 {"do": "Write the gametes. Each parent makes gametes with T or t.", "why": "Each gamete carries one of the two alleles."},
                 {"do": "Draw a 2 × 2 square, with T and t along the top and T and t down the side.", "why": "Every gamete from one parent can meet every gamete from the other."},
                 {"do": "Fill each box with the alleles from its row and column: TT, Tt, Tt, tt.", "why": "Each box is one possible offspring."},
                 {"do": "Only tt gives a dwarf plant.", "why": "Dwarf is recessive, so it needs two copies of t."},
                 {"do": "One box in four is tt.", "why": "The other three have at least one T, so they are tall."},
             ],
             "answer": "25% (1 in 4) chance of a dwarf plant. The ratio of tall to dwarf is 3 : 1."},
            _CHECK,
        ],
    },
    # ------------------------------------------------------------------ Ecology
    ("biology", "Ecology - Lesson 1"): {
        "title": "Ecosystems in two minutes",
        "steps": [
            {"type": "text", "title": "Living things and their surroundings", "body": [
                "An ecosystem is the interaction of a community of living organisms with the non-living parts of their environment.",
                "Living things depend on each other for food, shelter and more. This is called interdependence.",
                "In a stable community, all the species and environmental factors are in balance, so populations stay about the same size.",
            ]},
            {"type": "compare", "title": "Levels of organisation, using a pond",
             "head": ["Word", "Meaning", "Example"],
             "rows": [
                 ["Habitat", "The place where an organism lives", "A pond is the habitat of a frog"],
                 ["Population", "All the organisms of one species in an area", "All the frogs in the pond"],
                 ["Community", "All the species living in an area", "Frogs, fish, insects and algae"],
                 ["Ecosystem", "The community plus the non-living parts", "The pond, its water, light and temperature"],
             ]},
            {"type": "compare", "title": "Factors that affect a community",
             "head": ["Biotic (living)", "Abiotic (non-living)"],
             "rows": [
                 ["Availability of food", "Light intensity"],
                 ["New predators arriving", "Temperature"],
                 ["New pathogens", "Moisture levels"],
                 ["Competition between species", "Soil pH and mineral content"],
                 ["", "Wind intensity and direction"],
             ],
             "tip": "Exam tip: biotic comes from bio, meaning life."},
            {"type": "text", "title": "Competition", "body": [
                "Plants compete with each other for light, water, space and mineral ions from the soil.",
                "Animals compete for food, mates and territory.",
                "If one species is removed or added, other species in the community are affected.",
            ]},
            _CHECK,
        ],
    },
}
