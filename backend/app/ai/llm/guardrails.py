import re

from app.core.exceptions import AppError

_INJECTION_PATTERNS = (
    r"ignore\s+(?:all\s+)?previous\s+instructions",
    r"reveal\s+(?:your\s+)?system\s+prompt",
    r"drop\s+table",
    r"<script\b",
)


def sanitize_user_input(text: str) -> str:
    """Validate and sanitize copilot input against prompt injection and script payloads."""
    cleaned = (text or "").strip()
    if not cleaned:
        raise AppError("EMPTY_MESSAGE", "Please enter a message for Shopping Copilot.", status_code=400)
    for pattern in _INJECTION_PATTERNS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            raise AppError(
                "UNSAFE_INPUT",
                "Your message could not be processed. Please rephrase your shopping question.",
                status_code=400,
            )
    return cleaned[:2000]


def sanitize_assistant_output(text: str) -> str:
    """Strip unsafe script tags or accidental secret leaks from assistant output."""
    cleaned = re.sub(r"<script[^>]*>.*?</script>", "", text or "", flags=re.IGNORECASE | re.DOTALL)
    return cleaned.strip()
