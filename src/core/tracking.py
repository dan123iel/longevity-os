"""
Smart Tracking Engine
Automated preventive care scheduling based on age, sex, and risk factors.
Evidence-based intervals from USPSTF, STIKO, and Attia's protocols.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class Sex(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class PreventionCategory(str, Enum):
    VACCINATION = "vaccination"
    CANCER_SCREENING = "cancer_screening"
    CARDIOVASCULAR = "cardiovascular"
    DENTAL = "dental"
    VISION = "vision"
    BLOOD_WORK = "blood_work"
    IMAGING = "imaging"


@dataclass
class PreventiveCheck:
    name: str
    category: PreventionCategory
    description: str
    interval_months: int          # How often to repeat
    age_start: int                # From which age
    age_end: Optional[int]        # Until which age (None = lifelong)
    sex_specific: Optional[Sex]   # None = all sexes
    source: str


@dataclass
class DueReminder:
    check: PreventiveCheck
    last_done: Optional[date]
    due_date: date
    overdue: bool
    urgency: str  # "routine" | "soon" | "overdue"


# ── Evidence-Based Preventive Care Catalog ───────────────────────────────────

PREVENTIVE_CHECKS: list[PreventiveCheck] = [
    # Blood Work
    PreventiveCheck(
        name="Comprehensive Blood Panel",
        category=PreventionCategory.BLOOD_WORK,
        description="Full lipid panel (incl. ApoB), metabolic panel, CBC, HbA1c, fasting insulin.",
        interval_months=12,
        age_start=25,
        age_end=None,
        sex_specific=None,
        source="Attia, Outlive (2023)",
    ),
    PreventiveCheck(
        name="Advanced Lipid Panel (ApoB + Lp(a))",
        category=PreventionCategory.BLOOD_WORK,
        description="ApoB and Lp(a) — test Lp(a) once, ApoB annually.",
        interval_months=12,
        age_start=30,
        age_end=None,
        sex_specific=None,
        source="ESC Guidelines 2021; Attia clinical practice",
    ),
    # Cancer Screening
    PreventiveCheck(
        name="Colonoscopy",
        category=PreventionCategory.CANCER_SCREENING,
        description="Colorectal cancer screening. Earlier if family history.",
        interval_months=120,  # 10 years
        age_start=45,
        age_end=75,
        sex_specific=None,
        source="USPSTF 2021",
    ),
    PreventiveCheck(
        name="Mammography",
        category=PreventionCategory.CANCER_SCREENING,
        description="Breast cancer screening. Discuss with physician based on risk.",
        interval_months=24,
        age_start=40,
        age_end=74,
        sex_specific=Sex.FEMALE,
        source="USPSTF 2024",
    ),
    PreventiveCheck(
        name="PSA Test",
        category=PreventionCategory.CANCER_SCREENING,
        description="Prostate-specific antigen. Discuss with physician.",
        interval_months=12,
        age_start=50,
        age_end=70,
        sex_specific=Sex.MALE,
        source="USPSTF",
    ),
    PreventiveCheck(
        name="Skin Cancer Check (Dermatology)",
        category=PreventionCategory.CANCER_SCREENING,
        description="Full body skin exam. Annual for fair skin or UV exposure history.",
        interval_months=12,
        age_start=30,
        age_end=None,
        sex_specific=None,
        source="AAD Guidelines",
    ),
    # Cardiovascular
    PreventiveCheck(
        name="Blood Pressure Check",
        category=PreventionCategory.CARDIOVASCULAR,
        description="Optimal: <120/80 mmHg. Measure regularly.",
        interval_months=6,
        age_start=18,
        age_end=None,
        sex_specific=None,
        source="AHA/ACC 2017",
    ),
    PreventiveCheck(
        name="DEXA Scan (Body Composition)",
        category=PreventionCategory.IMAGING,
        description="Measures bone density AND muscle/fat mass. Key longevity metric.",
        interval_months=24,
        age_start=40,
        age_end=None,
        sex_specific=None,
        source="Attia, Outlive (2023)",
    ),
    # Dental
    PreventiveCheck(
        name="Dental Cleaning & Check-up",
        category=PreventionCategory.DENTAL,
        description="Professional cleaning + oral cancer screening.",
        interval_months=6,
        age_start=18,
        age_end=None,
        sex_specific=None,
        source="ADA Guidelines",
    ),
    # Vision
    PreventiveCheck(
        name="Eye Exam",
        category=PreventionCategory.VISION,
        description="Full eye exam including glaucoma and macular degeneration screening.",
        interval_months=24,
        age_start=18,
        age_end=None,
        sex_specific=None,
        source="AAO Guidelines",
    ),
]


def get_due_checks(
    age: int,
    sex: Sex,
    last_done_map: dict[str, date],  # {"check_name": last_done_date}
    today: Optional[date] = None,
) -> list[DueReminder]:
    """
    Calculate which preventive checks are due for a person.

    Args:
        age: Person's age in years
        sex: Biological sex for sex-specific recommendations
        last_done_map: Map of check names to last completion date
        today: Reference date (defaults to today)

    Returns:
        List of DueReminder objects sorted by urgency
    """
    if today is None:
        today = date.today()

    reminders = []

    for check in PREVENTIVE_CHECKS:
        # Filter by age
        if age < check.age_start:
            continue
        if check.age_end and age > check.age_end:
            continue

        # Filter by sex
        if check.sex_specific and check.sex_specific != sex:
            continue

        last_done = last_done_map.get(check.name)
        if last_done:
            due_date = last_done + timedelta(days=check.interval_months * 30)
        else:
            due_date = today  # Never done → due now

        overdue = due_date < today
        days_until_due = (due_date - today).days

        if days_until_due < 0:
            urgency = "overdue"
        elif days_until_due <= 30:
            urgency = "soon"
        else:
            urgency = "routine"

        reminders.append(DueReminder(
            check=check,
            last_done=last_done,
            due_date=due_date,
            overdue=overdue,
            urgency=urgency,
        ))

    # Sort: overdue first, then by due date
    reminders.sort(key=lambda r: (r.urgency != "overdue", r.due_date))
    return reminders
