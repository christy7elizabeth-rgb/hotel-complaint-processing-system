def determine_escalation(complaint_text: str) -> bool:
    text = complaint_text.lower()

    safety_keywords = [
        "water leaking",
        "water leakage",
        "electrical safety",
        "fire",
        "injury",
        "unsafe",
        "security threat",
    ]

    repeated_unresolved_keywords = [
        "contacted the reception twice",
        "reported this twice",
        "previous requests",
        "still not been resolved",
        "not yet been resolved",
    ]

    safety_risk = any(
        keyword in text for keyword in safety_keywords
    )

    repeated_unresolved = any(
        keyword in text for keyword in repeated_unresolved_keywords
    )

    return safety_risk or repeated_unresolved
