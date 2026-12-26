from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

ALLOWED_CLAIM_STATUSES = {"verified", "unverified", "contradicted"}
ALLOWED_UNCERTAINTY_LEVELS = {"low", "medium", "high"}


@dataclass(frozen=True)
class ClaimAssessment:
    claim_status: str
    uncertainty_level: str
    claim_verification_score: float
    explanation: str


def normalize_claim_assessment(
    raw_claim_status: Optional[str],
    raw_uncertainty_level: Optional[str],
    raw_claim_risk: Optional[float],
    has_reference_evidence: Optional[bool],
    judge_available: Optional[bool],
) -> ClaimAssessment:
    status = (raw_claim_status or "").strip().lower()
    uncertainty = (raw_uncertainty_level or "").strip().lower()

    if status not in ALLOWED_CLAIM_STATUSES:
        status = "unverified"
    if uncertainty not in ALLOWED_UNCERTAINTY_LEVELS:
        uncertainty = "high" if not judge_available else "medium"

    # Never report "verified" without explicit reference evidence or when LLM judge failed.
    if status == "verified" and (not has_reference_evidence or not judge_available):
        status = "unverified"
        if uncertainty == "low":
            uncertainty = "medium"

    if raw_claim_risk is None:
        risk = 70.0 if not judge_available else 40.0
    else:
        risk = max(0.0, min(100.0, float(raw_claim_risk)))

    score = max(0.0, min(100.0, 100.0 - risk))
    if status == "contradicted":
        score = min(score, 25.0)
        uncertainty = "high"

    if not judge_available:
        explanation = (
            "Fallback claim risk assessment (LLM judge unavailable); "
            "treated as unverified risk signal, not authoritative fact-checking."
        )
    elif status == "verified":
        explanation = "Claims align with supplied reference evidence (estimated risk signal)."
    elif status == "contradicted":
        explanation = "Potential contradiction detected in claims; requires manual review."
    else:
        explanation = (
            "No authoritative external evidence supplied; claims remain unverified "
            "(risk estimate only)."
        )

    return ClaimAssessment(
        claim_status=status,
        uncertainty_level=uncertainty,
        claim_verification_score=round(score, 2),
        explanation=explanation,
    )