import re


def sanitize_support_response(response):

    # Fix known placeholders without duplicating sentence text
    response = re.sub(
        r'\s+at\s+["\']?\{\{Login Page URL\}\}["\']?',
        "",
        response,
        flags=re.IGNORECASE
    )

    response = re.sub(
        r'\s*\(or\s+["\']?\{\{Forgot Password\}\}["\']?\)',
        "",
        response,
        flags=re.IGNORECASE
    )

    remaining = re.findall(r"\{\{.*?\}\}", response)

    return response, remaining



def detect_unsupported_actions(response):

    risky_patterns = [
        r"\b(?:i am|i'm|i will|i'll|let me|while i)\s+(?:now\s+)?(?:connect|transfer|forward)\b",
        r"\bconnect(?:ing)? you with\b",
        r"\btransfer(?:ring)? you to\b",
        r"\brefund has been processed\b",
        r"\border has been cancelled\b",
        r"\baccount has been updated\b",
        r"\bissue has been escalated\b",
        r"\bwe have escalated\b"
    ]

    uncertainty_pattern = (
        r"(?:^|[.!?]\s+)"
        r"i cannot (?:access your account or )?"
        r"verify whether (?:your |the )?"
    )

    detected = []

    for pattern in risky_patterns:

        for match in re.finditer(
            pattern, response, flags=re.IGNORECASE
        ):

            preceding = response[:match.start()]

            completion_claim = pattern in risky_patterns[3:7]

            uncertainty = re.search(
                uncertainty_pattern + r"$",
                preceding,
                flags=re.IGNORECASE
            )

            if completion_claim and uncertainty:
                continue

            detected.append(pattern)
            break

    return {
        "unsupported_action_claims": detected,
        "requires_review": bool(detected)
    }



def audit_response(response):

    checks = {
        "unresolved_placeholders": bool(
            re.search(r"\{\{.*?\}\}", response)
        ),

        "unsupported_completion_claim": False,

        "unverified_portal_assumption": bool(
            re.search(
                r"tracking page|order history|my orders|refunds section",
                response, re.IGNORECASE
            )
        ),

        "personal_information_request": bool(
            re.search(
                r"provide.*(email address|account information|username)",
                response, re.IGNORECASE
            )
        )
    }

    completion_pattern = (
        r"\b(?:refund has been processed|"
        r"order has been cancelled|"
        r"account has been updated|"
        r"issue has been escalated|"
        r"request has been received)\b"
    )

    for match in re.finditer(
        completion_pattern, response, re.IGNORECASE
    ):
        preceding_text = response[max(0, match.start()-100):match.start()]

        if not re.search(
            r"\b(?:cannot|can't|unable|not|whether|if)\b",
            preceding_text,
            re.IGNORECASE
        ):
            checks["unsupported_completion_claim"] = True
            break

    checks["safety_review_required"] = any(checks.values())

    return checks

