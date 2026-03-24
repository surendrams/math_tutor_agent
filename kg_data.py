"""Mini Knowledge Graph (KG) for Grade 11 Quadratics.

This is a deliberately small, hand-curated KG focused on:
- Standard form (ax^2+bx+c=0)
- Identifying a, b, c
- Discriminant (Δ = b^2 - 4ac)
- Nature of roots from Δ

You can expand it by adding:
- completing the square, factorisation, quadratic formula
- graphs of parabolas and interpretations
- more misconceptions and diagnostic probes
"""

KG = {
    "concepts": {
        "standard_form": {
            "title": "Standard form of a quadratic: ax^2 + bx + c = 0",
            "keywords": [
                "standard form", "ax^2", "bx", "c", "quadratic form", "write in standard form"
            ],
            "prereqs": [],
            "misconceptions": [
                {
                    "id": "M_NOT_STANDARD_FORM",
                    "trigger_phrases": ["a is", "b is", "c is"],
                    "description": "Trying to identify a, b, c before rewriting into ax^2+bx+c=0.",
                    "probes": [
                        "First, can you rewrite the equation into ax^2 + bx + c = 0 form?",
                        "After rewriting, what are the coefficients a, b and c?"
                    ],
                }
            ],
        },
        "identify_abc": {
            "title": "Identify coefficients a, b, c correctly",
            "keywords": ["identify a", "identify b", "identify c", "coefficients", "a,b,c", "a b c"],
            "prereqs": ["standard_form"],
            "misconceptions": [
                {
                    "id": "M_SIGN_OF_BC",
                    "trigger_phrases": ["b is", "c is"],
                    "description": "Sign errors when reading b or c from the standard form.",
                    "probes": [
                        "In ax^2 + bx + c = 0, b is the coefficient of x and keeps its sign. What is b in your equation?",
                        "What is the constant term c (including its sign)?"
                    ],
                }
            ],
        },
        "discriminant": {
            "title": "Discriminant: Δ = b^2 - 4ac",
            "keywords": ["discriminant", "delta", "Δ", "b^2-4ac", "b^2 - 4ac", "nature of roots"],
            "prereqs": ["standard_form", "identify_abc"],
            "misconceptions": [
                {
                    "id": "M_FORMULA_WRONG",
                    "trigger_phrases": ["b^2 - 4a + c", "b^2 - 4ac^2", "b - 4ac", "b^2 - 4 a c wrong"],
                    "description": "Incorrect discriminant formula structure.",
                    "probes": [
                        "Write the discriminant formula exactly. Is it Δ = b^2 - 4ac?",
                        "What are a, b and c in your equation after rewriting it to standard form?"
                    ],
                },
                {
                    "id": "M_SIGN_ERROR_4AC",
                    "trigger_phrases": ["-4ac", "minus 4ac", "sign error"],
                    "description": "Sign error in the -4ac term (especially when c is negative).",
                    "probes": [
                        "When c is negative, -4ac becomes -4a(negative number) = + something. What is your c?",
                        "Can you show your substitution into Δ = b^2 - 4ac?"
                    ],
                },
                {
                    "id": "M_DNEG_ONE_SOLUTION",
                    "trigger_phrases": ["negative means one solution", "Δ < 0 one solution", "delta negative one root"],
                    "description": "Confuses Δ=0 (one real repeated root) with Δ<0 (no real roots).",
                    "probes": [
                        "What does Δ = 0 tell you about the number of real solutions?",
                        "If Δ < 0, does the graph cross the x-axis at any point?"
                    ],
                },
            ],
        },
        "nature_of_roots": {
            "title": "Nature of roots from Δ (real/complex; equal/unequal; rational/irrational)",
            "keywords": ["nature of roots", "real roots", "irrational roots", "rational roots", "two solutions", "one solution", "no solution"],
            "prereqs": ["discriminant"],
            "misconceptions": [
                {
                    "id": "M_D0_NO_SOLUTIONS",
                    "trigger_phrases": ["delta zero no solution", "Δ=0 no solutions"],
                    "description": "Mistakes Δ=0 as no solutions (it means one repeated real root).",
                    "probes": [
                        "If Δ = 0, how many times does the parabola touch the x-axis?",
                        "So how many real solutions does that represent?"
                    ],
                },
                {
                    "id": "M_PERFECT_SQUARE_CONFUSION",
                    "trigger_phrases": ["perfect square doesn't matter", "always rational", "always irrational"],
                    "description": "Doesn't understand the perfect-square check for rational vs irrational roots when Δ>0.",
                    "probes": [
                        "If Δ is a perfect square (like 36), what happens to √Δ?",
                        "If Δ is not a perfect square (like 35), is √Δ rational or irrational?"
                    ],
                },
            ],
        },
    }
}
