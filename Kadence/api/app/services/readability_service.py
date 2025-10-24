import textstat

def calculate_all_scores(text: str) -> dict:
    """
    Helper to calculate all readability scores and return them as a dictionary.
    """
    return {
        "flesch_kincaid_grade": textstat.flesch_kincaid_grade(text),
        "flesch_reading_ease": textstat.flesch_reading_ease(text),
        "gunning_fog_index": textstat.gunning_fog(text),
        "automated_readability_index": textstat.automated_readability_index(text),
        "smog_grade_level": textstat.smog_index(text),
        "coleman_liau_index": textstat.coleman_liau_index(text),
    }