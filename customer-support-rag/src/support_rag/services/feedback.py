from difflib import SequenceMatcher

from support_rag.models import SuggestionFeedback

EDITED_MIN_RATIO = 0.5


def _norm(text: str) -> str:
    return " ".join(text.split()).casefold()


def classify_feedback(suggested: str, final: str) -> SuggestionFeedback:
    """Compare the suggestion with the resolution the agent actually saved."""
    suggested, final = _norm(suggested), _norm(final)
    if suggested == final:
        return SuggestionFeedback.accepted
    if suggested in final or final in suggested:
        return SuggestionFeedback.edited
    if SequenceMatcher(None, suggested, final).ratio() >= EDITED_MIN_RATIO:
        return SuggestionFeedback.edited
    return SuggestionFeedback.rejected
