"""Component 2 - Personality Profiling and Consistency Verification (J26-IT-385).

This sub-package holds the behavioural *text* trait estimator (T_beh from the
written answers): feature blocks, training, inference and its SHAP explanations.
The questionnaire scorer, scenario key, fusion and consistency score are the
modules one level up (psychometric.py, sjt.py, fusion.py, explain.py).
"""

TRAITS = ["OPN", "CON", "EXT", "AGR", "NEU"]
TRAIT_NAMES = {
    "OPN": "Openness",
    "CON": "Conscientiousness",
    "EXT": "Extraversion",
    "AGR": "Agreeableness",
    "NEU": "Neuroticism",
}
