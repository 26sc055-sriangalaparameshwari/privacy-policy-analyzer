import re


# =========================
# DATA DETECTION
# =========================

DATA_PATTERNS = {

    "Identity data":
        r"\b(name|full name|identity|date of birth|dob|age|gender)\b",

    "Contact data":
        r"\b(email|e-mail|phone|telephone|mobile number|address)\b",

    "Location data":
        r"\b(location|geolocation|gps|precise location)\b",

    "Device data":
        r"\b(device information|device id|advertising id|browser|operating system|ip address)\b",

    "Usage data":
        r"\b(usage data|activity|clicks|pages viewed|interaction|analytics)\b",

    "Financial data":
        r"\b(card number|credit card|debit card|bank account|payment information|financial information)\b",

    "Biometric data":
        r"\b(face|facial|fingerprint|biometric|voiceprint)\b",

    "Health data":
        r"\b(health|medical|diagnosis|prescription)\b",

    "Children's data":
        r"\b(children|child|minor|under 13|under 16)\b"
}


# =========================
# PURPOSE DETECTION
# =========================

PURPOSE_PATTERNS = {

    "Service delivery":
        r"\b(provide|deliver|operate|maintain|process).*?\b(service|services|account|product)\b",

    "Improvement":
        r"\b(improve|enhance|develop|optimi[sz]e)\b",

    "Personalization":
        r"\b(personali[sz]|recommend|tailor|customi[sz])\b",

    "Analytics":
        r"\b(analytics|analy[sz]e|measure|statistics)\b",

    "Marketing":
        r"\b(marketing|advertis|promotional|promotion|offers|campaign)\b",

    "Security":
        r"\b(security|fraud|abuse|protect|detect suspicious)\b"
}


# =========================
# SHARING DETECTION
# =========================

SHARING_PATTERNS = {

    "Service providers":
        r"\b(service providers?|vendors?|processors?)\b",

    "Analytics partners":
        r"\b(analytics providers?|analytics partners?)\b",

    "Advertising partners":
        r"\b(advertising partners?|advertisers?|ad networks?)\b",

    "Business partners":
        r"\b(partners?|affiliates?)\b",

    "Authorities":
        r"\b(law enforcement|government authorities?|legal authorities?)\b",

    "Third parties":
        r"\b(third[- ]part(?:y|ies))\b"
}


# =========================
# ATTENTION CLAUSES
# =========================

ATTENTION_PATTERNS = [

    (
        "Broad retention",
        r"\b(as long as necessary|as long as we need|for as long as necessary)\b",
        "The retention period is broad rather than a specific duration."
    ),

    (
        "Third-party sharing",
        r"\b(share|disclose|provide).*?\b(third[- ]part(?:y|ies)|partners?|advertisers?|service providers?)\b",
        "The policy indicates that personal information may be shared outside the organization."
    ),

    (
        "International transfer",
        r"\b(transferred|transfer|stored).*?\b(other countries|international|outside .* country)\b",
        "The text indicates that information may move across borders."
    ),

    (
        "Targeted advertising",
        r"\b(targeted|personalized).*?\b(advertis|marketing)\b",
        "The text links personal information or activity with advertising."
    ),

    (
        "Policy changes",
        r"\b(update|change|modify|amend).*?\b(this policy|privacy policy)\b",
        "The organization reserves the ability to change the privacy policy."
    ),

    (
        "Broad business purpose",
        r"\b(legitimate business purposes?|business purposes?)\b",
        "The purpose is broad and may cover multiple business activities."
    )
]


# =========================
# USER RIGHTS
# =========================

RIGHT_PATTERNS = {

    "Access":
        r"\b(request|right).*?\b(access|obtain)\b",

    "Correction":
        r"\b(correct|correction|rectif)\b",

    "Deletion":
        r"\b(delete|deletion|erase|erasure)\b",

    "Opt-out":
        r"\b(opt[- ]out|unsubscribe|withdraw consent)\b"
}


# =========================
# SENTENCE SPLITTER
# =========================

def sentences(text):

    return [
        s.strip()
        for s in re.split(
            r"(?<=[.!?])\s+",
            text.replace("\n", " ")
        )
        if s.strip()
    ]


# =========================
# EVIDENCE FINDER
# =========================

def first_evidence(text, pattern):

    for sentence in sentences(text):

        if re.search(
            pattern,
            sentence,
            re.I
        ):

            return sentence[:350]

    return ""


# =========================
# GENERAL DETECTOR
# =========================

def detect(patterns, text):

    found = []

    for label, pattern in patterns.items():

        if re.search(
            pattern,
            text,
            re.I | re.S
        ):

            found.append(label)

    return found


# =========================
# MAIN ANALYZER
# =========================

def analyze_policy(text):

    text = text.strip()


    # Detect information
    data_categories = detect(
        DATA_PATTERNS,
        text
    )


    # Detect purposes
    purposes = detect(
        PURPOSE_PATTERNS,
        text
    )


    # Detect sharing
    sharing = detect(
        SHARING_PATTERNS,
        text
    )


    # Detect rights
    rights = detect(
        RIGHT_PATTERNS,
        text
    )


    # =========================
    # RETENTION
    # =========================

    retention_match = re.search(

        r"(.{0,180}\b(retain|retention|keep|stored|store)\b.{0,240})",

        text,

        re.I | re.S

    )


    retention = (
        retention_match.group(1).strip()
        if retention_match
        else ""
    )


    # =========================
    # ATTENTION
    # =========================

    attention = []

    for title, pattern, explanation in ATTENTION_PATTERNS:

        evidence = first_evidence(
            text,
            pattern
        )

        if evidence:

            attention.append({

                "title": title,

                "explanation":
                    explanation,

                "evidence":
                    evidence

            })


    # =========================
    # RISK SCORE
    # =========================

    score = 0


    score += min(
        30,
        len(data_categories) * 3
    )


    score += min(
        20,
        len(sharing) * 4
    )


    score += min(
        15,
        len(purposes) * 2
    )


    score += min(
        25,
        len(attention) * 5
    )


    if not retention:

        score += 10


    score = min(
        100,
        score
    )


    # =========================
    # RISK LEVEL
    # =========================

    if score < 30:

        level = "LOW"

    elif score < 60:

        level = "MEDIUM"

    else:

        level = "HIGH"


    # =========================
    # FINDINGS
    # =========================

    findings = []


    if data_categories:

        findings.append({

            "category":
                "Data collection",

            "explanation":
                "The policy appears to mention: "
                + ", ".join(data_categories)
                + "."

        })


    if purposes:

        findings.append({

            "category":
                "Purpose",

            "explanation":
                "Stated purposes include: "
                + ", ".join(purposes)
                + "."

        })


    if sharing:

        findings.append({

            "category":
                "Sharing",

            "explanation":
                "Potential recipients include: "
                + ", ".join(sharing)
                + "."

        })


    if retention:

        findings.append({

            "category":
                "Retention",

            "explanation":
                "A retention-related statement was detected."

        })

    else:

        findings.append({

            "category":
                "Retention",

            "explanation":
                "A clear retention period was not detected."

        })


    if rights:

        findings.append({

            "category":
                "User rights",

            "explanation":
                "The text appears to mention: "
                + ", ".join(rights)
                + "."

        })


    # =========================
    # USER TIPS
    # =========================

    tips = []


    if sharing:

        tips.append(
            "Check which third parties receive your information and why."
        )


    if (
        "Marketing" in purposes
        or
        "Advertising partners" in sharing
    ):

        tips.append(
            "Look for marketing/advertising controls and opt-out choices."
        )


    if not retention:

        tips.append(
            "Look for a specific retention period or deletion rule."
        )


    if "International transfer" in [
        x["title"]
        for x in attention
    ]:

        tips.append(
            "Check where your data may be stored or transferred."
        )


    if "Deletion" in rights:

        tips.append(
            "The policy appears to describe a deletion-related right."
        )


    if not tips:

        tips.append(
            "Read the original policy for details before making a privacy decision."
        )


    # =========================
    # RETURN RESULT
    # =========================

    return {

        "data_categories":
            data_categories,

        "purposes":
            purposes,

        "sharing":
            sharing,

        "retention":
            retention,

        "rights":
            rights,

        "attention":
            attention,

        "findings":
            findings,

        "tips":
            tips,

        "risk_score":
            score,

        "risk_level":
            level
    }
