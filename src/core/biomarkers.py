"""
Biomarker Core Models
Key longevity biomarkers based on Peter Attia's Medicine 3.0 framework.
"""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class BiomarkerCategory(str, Enum):
    CARDIOVASCULAR = "cardiovascular"
    METABOLIC = "metabolic"
    HORMONAL = "hormonal"
    INFLAMMATION = "inflammation"
    COGNITIVE = "cognitive"
    NUTRITION = "nutrition"


class EvidenceLevel(str, Enum):
    """How strongly a biomarker predicts longevity outcomes."""
    HIGH = "high"       # Strong evidence from multiple RCTs / Attia Tier 1
    MODERATE = "moderate"
    LOW = "low"
    EXPERIMENTAL = "experimental"


@dataclass
class BiomarkerReference:
    """
    Optimal ranges based on longevity research
    (NOT just standard lab 'normal' ranges).
    """
    name: str
    unit: str
    category: BiomarkerCategory
    evidence_level: EvidenceLevel
    optimal_min: Optional[float]
    optimal_max: Optional[float]
    description: str
    source: str  # e.g. "Attia, Outlive (2023)"


@dataclass
class BiomarkerEntry:
    """A single measurement of a biomarker for a user."""
    biomarker_name: str
    value: float
    unit: str
    measured_on: date
    lab_name: Optional[str] = None
    notes: Optional[str] = None


# ── Priority Biomarkers (Attia's "Big 5" + extensions) ──────────────────────

LONGEVITY_BIOMARKERS: dict[str, BiomarkerReference] = {
    # Cardiovascular
    "apob": BiomarkerReference(
        name="ApoB",
        unit="mg/dL",
        category=BiomarkerCategory.CARDIOVASCULAR,
        evidence_level=EvidenceLevel.HIGH,
        optimal_min=None,
        optimal_max=60.0,
        description="Primary marker of atherogenic particle burden. Better predictor than LDL-C.",
        source="Attia, Outlive (2023); ESC Guidelines 2021",
    ),
    "lpa": BiomarkerReference(
        name="Lp(a)",
        unit="nmol/L",
        category=BiomarkerCategory.CARDIOVASCULAR,
        evidence_level=EvidenceLevel.HIGH,
        optimal_min=None,
        optimal_max=75.0,
        description="Genetically determined. High levels = major ASCVD risk. Test once.",
        source="Attia, Outlive (2023)",
    ),
    # Metabolic
    "hba1c": BiomarkerReference(
        name="HbA1c",
        unit="%",
        category=BiomarkerCategory.METABOLIC,
        evidence_level=EvidenceLevel.HIGH,
        optimal_min=None,
        optimal_max=5.3,
        description="3-month average blood glucose. Key metabolic health indicator.",
        source="ADA Standards of Care 2024",
    ),
    "fasting_insulin": BiomarkerReference(
        name="Fasting Insulin",
        unit="μIU/mL",
        category=BiomarkerCategory.METABOLIC,
        evidence_level=EvidenceLevel.HIGH,
        optimal_min=None,
        optimal_max=6.0,
        description="Earliest signal of insulin resistance, before glucose dysregulation.",
        source="Attia, Outlive (2023)",
    ),
    # Inflammation
    "hs_crp": BiomarkerReference(
        name="hs-CRP",
        unit="mg/L",
        category=BiomarkerCategory.INFLAMMATION,
        evidence_level=EvidenceLevel.HIGH,
        optimal_min=None,
        optimal_max=1.0,
        description="High-sensitivity CRP. Marker of systemic inflammation.",
        source="JUPITER Trial; Ridker et al.",
    ),
    # Hormonal
    "igf1": BiomarkerReference(
        name="IGF-1",
        unit="ng/mL",
        category=BiomarkerCategory.HORMONAL,
        evidence_level=EvidenceLevel.MODERATE,
        optimal_min=100.0,
        optimal_max=200.0,
        description="Growth factor. Complex longevity relationship — context-dependent.",
        source="Attia, Outlive (2023)",
    ),
    # Nutrition
    "vitamin_d": BiomarkerReference(
        name="Vitamin D (25-OH)",
        unit="ng/mL",
        category=BiomarkerCategory.NUTRITION,
        evidence_level=EvidenceLevel.MODERATE,
        optimal_min=40.0,
        optimal_max=60.0,
        description="Most people are deficient. Immune function, bone health, mood.",
        source="Kast, Der Ernährungskompass (2018)",
    ),
    "ferritin": BiomarkerReference(
        name="Ferritin",
        unit="ng/mL",
        category=BiomarkerCategory.NUTRITION,
        evidence_level=EvidenceLevel.MODERATE,
        optimal_min=50.0,
        optimal_max=150.0,
        description="Iron storage marker. Both deficiency and excess are harmful.",
        source="WHO Guidelines; Attia clinical practice",
    ),
}
