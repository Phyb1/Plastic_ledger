from plastic_ledger.models import PuzzleResult, PuzzleSubmission

EXPECTED_TERMS = {
    "time_def": ("lived", "experience", "rest", "uptime"),
    "value_def": ("attention", "faith"),
    "aware_digits_def": ("memory", "remembers", "hands", "container"),
    "dimensions_def": ("wavelength", "radio", "station", "layer"),
    "names_def": ("tag", "label", "energy"),
}


def verify_containment_sequence(submission: PuzzleSubmission) -> PuzzleResult:
    """Validate the Five-Line Equation to contain Vane's 400-satoshi cursed cluster."""
    checks = {
        "Time": any(w in submission.time_def.lower() for w in EXPECTED_TERMS["time_def"]),
        "Value": any(w in submission.value_def.lower() for w in EXPECTED_TERMS["value_def"]),
        "Aware Digits": any(
            w in submission.aware_digits_def.lower() for w in EXPECTED_TERMS["aware_digits_def"]
        ),
        "Dimensions": any(
            w in submission.dimensions_def.lower() for w in EXPECTED_TERMS["dimensions_def"]
        ),
        "Names": any(w in submission.names_def.lower() for w in EXPECTED_TERMS["names_def"]),
    }

    missing = [name for name, passed in checks.items() if not passed]
    if missing:
        return PuzzleResult(
            contained=False,
            cluster_sats=400,
            feedback=(
                f"Quartz shield unstable. Re-align: {', '.join(missing)}. "
                "Remember Sera's five-line equation from Chapter 6."
            ),
            reward_code=None,
        )

    return PuzzleResult(
        contained=True,
        cluster_sats=400,
        feedback=(
            "Lead cylinder sealed inside Sera's quartz-shielded vault. The emotion traces quiet down. "
            "Use code QUARTZ-VAULT-340 for 21% off the DRM-free EPUB."
        ),
        reward_code="QUARTZ-VAULT-340",
    )
