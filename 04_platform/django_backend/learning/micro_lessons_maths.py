"""
Maths micro-lessons (AQA GCSE Mathematics 8300). One for each of the seven topics (Number, Algebra, Graphs, Ratio,
Geometry, Pythagoras and trigonometry, Probability and statistics). The format is described in micro_lessons.py.

Most Maths questions are typed answers, so the check step asks those. These need a teacher's read before launch.
The titles must match the lesson titles exactly.
"""

_CHECK = {"type": "check", "title": "Check yourself", "count": 3}

MICRO = {
    ("mathematics", "1.7 - Fractions - Introduction & how to Simplify"): {
        "title": "Simplifying fractions in two minutes",
        "steps": [
            {"type": "text", "title": "Top and bottom", "body": [
                "In a fraction, the numerator is the top number and the denominator is the bottom number.",
                "Equivalent fractions have the same value, for example 1/2 = 2/4 = 3/6.",
                "To simplify, divide the numerator and the denominator by the same number. Use the highest common factor (HCF) to simplify in one go.",
            ]},
            {"type": "compare", "title": "Simplifying examples",
             "head": ["Fraction", "Divide top and bottom by", "Simplest form"],
             "rows": [
                 ["4/10", "2", "2/5"],
                 ["12/18", "6", "2/3"],
                 ["18/24", "6", "3/4"],
                 ["7/21", "7", "1/3"],
             ],
             "tip": "Exam tip: a fraction is fully simplified when the top and bottom share no common factor except 1."},
            {"type": "worked", "title": "Simplify 18/24",
             "problem": "Write 18/24 in its simplest form.",
             "lines": [
                 {"do": "List the factors of 18: 1, 2, 3, 6, 9, 18.", "why": "You need the common factors of both numbers."},
                 {"do": "List the factors of 24: 1, 2, 3, 4, 6, 8, 12, 24.", "why": "Look for the largest number in both lists."},
                 {"do": "The highest common factor is 6.", "why": "It is the biggest factor that both share."},
                 {"do": "Divide top and bottom by 6: 18 ÷ 6 = 3 and 24 ÷ 6 = 4.", "why": "Dividing both by the same number keeps the value."},
             ],
             "answer": "3/4"},
            _CHECK,
        ],
    },
    ("mathematics", "2.10 - Expanding Double Brackets"): {
        "title": "Double brackets in two minutes",
        "steps": [
            {"type": "text", "title": "Multiply everything by everything", "body": [
                "To expand two brackets, multiply each term in the first bracket by each term in the second.",
                "FOIL is one way to remember the four products: First, Outer, Inner, Last.",
                "Then collect the like terms. The two middle terms usually combine.",
            ]},
            {"type": "worked", "title": "Expand (x + 3)(x + 5)",
             "problem": "Expand and simplify (x + 3)(x + 5).",
             "lines": [
                 {"do": "First: x × x = x².", "why": "The first term in each bracket."},
                 {"do": "Outer: x × 5 = 5x.", "why": "The outer two terms."},
                 {"do": "Inner: 3 × x = 3x.", "why": "The inner two terms."},
                 {"do": "Last: 3 × 5 = 15.", "why": "The last term in each bracket."},
                 {"do": "Collect like terms: 5x + 3x = 8x.", "why": "Both are x terms."},
             ],
             "answer": "x² + 8x + 15"},
            {"type": "text", "title": "Check your answer", "body": [
                "Try x = 1 in the brackets and in your answer. (1 + 3)(1 + 5) = 4 × 6 = 24, and 1 + 8 + 15 = 24. They match.",
                "Watch the signs. A negative times a negative is positive, so (x − 2)(x − 3) = x² − 5x + 6.",
            ]},
            _CHECK,
        ],
    },
    ("mathematics", "3.1 - What is 'y = mx + c'"): {
        "title": "y = mx + c in two minutes",
        "steps": [
            {"type": "text", "title": "The equation of a straight line", "body": [
                "Every straight line can be written as y = mx + c.",
                "m is the gradient: how steep the line is. c is where the line crosses the y-axis.",
                "x and y are the coordinates of any point on the line.",
            ]},
            {"type": "compare", "title": "Reading y = 2x + 1",
             "head": ["Part", "Meaning", "In y = 2x + 1"],
             "rows": [
                 ["m", "Gradient: up for each 1 across", "2"],
                 ["c", "The y-intercept: where it crosses the y-axis", "1"],
             ],
             "tip": "Exam tip: gradient = change in y ÷ change in x. A line going down has a negative gradient."},
            {"type": "worked", "title": "Write the equation",
             "problem": "A line has gradient 3 and crosses the y-axis at −2. What is its equation?",
             "lines": [
                 {"do": "Write the general form: y = mx + c.", "why": "This is the pattern for every straight line."},
                 {"do": "Gradient 3, so m = 3.", "why": "Gradient is m."},
                 {"do": "Crosses the y-axis at −2, so c = −2.", "why": "The y-intercept is c."},
             ],
             "answer": "y = 3x − 2"},
            _CHECK,
        ],
    },
    ("mathematics", "4.6 - Proportional Division"): {
        "title": "Sharing in a ratio in two minutes",
        "steps": [
            {"type": "text", "title": "Parts of a ratio", "body": [
                "A ratio such as 2 : 3 says how many equal parts each person gets.",
                "Add the parts to find the total number of parts. Divide the amount by that to find one part.",
                "Then multiply to find each share.",
            ]},
            {"type": "worked", "title": "Share £60 in the ratio 2 : 3",
             "problem": "Share £60 between Asha and Ben in the ratio 2 : 3.",
             "lines": [
                 {"do": "Add the parts: 2 + 3 = 5.", "why": "There are 5 equal parts in total."},
                 {"do": "Find one part: £60 ÷ 5 = £12.", "why": "Each part is the same size."},
                 {"do": "Asha gets 2 × £12 = £24.", "why": "She has 2 parts."},
                 {"do": "Ben gets 3 × £12 = £36.", "why": "He has 3 parts."},
                 {"do": "Check: £24 + £36 = £60.", "why": "The shares must add back to the total."},
             ],
             "answer": "Asha £24 and Ben £36"},
            {"type": "compare", "title": "The method in three steps",
             "head": ["Step", "What to do"],
             "rows": [
                 ["1", "Add the parts of the ratio"],
                 ["2", "Divide the total by that number to find 1 part"],
                 ["3", "Multiply 1 part by each number in the ratio"],
             ]},
            _CHECK,
        ],
    },
    ("mathematics", "5.14 - Circles - Area & Circumference"): {
        "title": "Circles in two minutes",
        "steps": [
            {"type": "text", "title": "Radius, diameter, circumference", "body": [
                "The radius r goes from the centre to the edge. The diameter d goes across through the centre, so d = 2r.",
                "The circumference is the distance round the circle: C = πd, or C = 2πr.",
                "The area is the space inside: A = πr².",
            ]},
            {"type": "worked", "title": "Circle with radius 5 cm",
             "problem": "A circle has a radius of 5 cm. Find the circumference and the area, to 1 decimal place.",
             "lines": [
                 {"do": "Circumference: C = 2 × π × 5 = 10π.", "why": "C = 2πr."},
                 {"do": "10π = 31.4 cm to 1 decimal place.", "why": "Use the π button on your calculator."},
                 {"do": "Area: A = π × 5² = 25π.", "why": "Square the radius first, then multiply by π."},
                 {"do": "25π = 78.5 cm² to 1 decimal place.", "why": "Area is in square units."},
             ],
             "answer": "C = 31.4 cm and A = 78.5 cm²"},
            {"type": "compare", "title": "Which formula?",
             "head": ["Question asks for", "Use", "Units"],
             "rows": [
                 ["Distance round the edge", "C = 2πr or C = πd", "cm"],
                 ["Space inside the circle", "A = πr²", "cm²"],
             ],
             "tip": "Exam tip: check whether you are given the radius or the diameter."},
            _CHECK,
        ],
    },
    ("mathematics", "6.3 - SOH CAH TOA - Sin, Cos & Tan"): {
        "title": "SOH CAH TOA in two minutes",
        "steps": [
            {"type": "text", "title": "Name the sides first", "body": [
                "Trigonometry works in right-angled triangles. Name the sides from the angle you are using.",
                "The hypotenuse is the longest side, opposite the right angle.",
                "The opposite is across from the angle. The adjacent is next to the angle.",
            ]},
            {"type": "compare", "title": "Choosing the ratio",
             "head": ["Sides involved", "Ratio", "Formula"],
             "rows": [
                 ["Opposite and hypotenuse", "sin", "sin θ = O ÷ H"],
                 ["Adjacent and hypotenuse", "cos", "cos θ = A ÷ H"],
                 ["Opposite and adjacent", "tan", "tan θ = O ÷ A"],
             ],
             "tip": "Exam tip: write the two sides you have and the one you want. That tells you which ratio."},
            {"type": "worked", "title": "Find a side",
             "problem": "In a right-angled triangle the hypotenuse is 10 cm and one angle is 30°. Find the side opposite that angle.",
             "lines": [
                 {"do": "You have the hypotenuse and want the opposite, so use sin.", "why": "SOH: sin = Opposite ÷ Hypotenuse."},
                 {"do": "Write: sin 30° = x ÷ 10.", "why": "x is the opposite side."},
                 {"do": "Rearrange: x = 10 × sin 30°.", "why": "Multiply both sides by 10."},
                 {"do": "sin 30° = 0.5, so x = 10 × 0.5.", "why": "Use your calculator in degree mode."},
             ],
             "answer": "5 cm"},
            _CHECK,
        ],
    },
    ("mathematics", "7.5 - Tree Diagrams"): {
        "title": "Tree diagrams in two minutes",
        "steps": [
            {"type": "text", "title": "Following the branches", "body": [
                "A tree diagram shows the outcomes of two or more events, with a probability on each branch.",
                "The probabilities on the branches from one point add up to 1.",
                "Multiply along the branches to find the probability of a whole outcome. Add the outcomes you want.",
            ]},
            {"type": "worked", "title": "Two counters, with replacement",
             "problem": "A bag has 3 red and 2 blue counters. A counter is taken, replaced, and another is taken. Find P(two red) and P(one of each).",
             "lines": [
                 {"do": "P(red) = 3/5 and P(blue) = 2/5 on every pick.", "why": "The counter is replaced, so nothing changes."},
                 {"do": "P(red, red) = 3/5 × 3/5 = 9/25.", "why": "Multiply along the branches for AND."},
                 {"do": "P(red, blue) = 3/5 × 2/5 = 6/25, and P(blue, red) = 2/5 × 3/5 = 6/25.", "why": "There are two ways to get one of each."},
                 {"do": "Add them: 6/25 + 6/25 = 12/25.", "why": "Add the outcomes for OR."},
             ],
             "answer": "P(two red) = 9/25 and P(one of each) = 12/25"},
            {"type": "compare", "title": "The two rules",
             "head": ["Word", "Do this", "Where"],
             "rows": [
                 ["AND", "Multiply", "Along the branches"],
                 ["OR", "Add", "The ends of the branches you want"],
             ],
             "tip": "Exam tip: check that all the outcomes add up to 1."},
            _CHECK,
        ],
    },
}
