"""
Tests for the Smart Tracking Engine
"""

from datetime import date, timedelta
import pytest

from src.core.tracking import Sex, get_due_checks


def test_no_checks_done_returns_all_due():
    """If nothing has ever been done, all age-appropriate checks should be due."""
    reminders = get_due_checks(age=40, sex=Sex.MALE, last_done_map={}, today=date.today())
    assert len(reminders) > 0
    assert all(r.overdue or r.urgency in ("overdue", "soon", "routine") for r in reminders)


def test_sex_specific_checks_filtered():
    """Mammography should not appear for male users."""
    reminders = get_due_checks(age=50, sex=Sex.MALE, last_done_map={}, today=date.today())
    names = [r.check.name for r in reminders]
    assert "Mammography" not in names


def test_age_filtering():
    """Colonoscopy should not appear for users under 45."""
    reminders = get_due_checks(age=35, sex=Sex.FEMALE, last_done_map={}, today=date.today())
    names = [r.check.name for r in reminders]
    assert "Colonoscopy" not in names


def test_recently_done_check_not_overdue():
    """A check done last week should not be overdue."""
    last_week = date.today() - timedelta(days=7)
    reminders = get_due_checks(
        age=40,
        sex=Sex.FEMALE,
        last_done_map={"Dental Cleaning & Check-up": last_week},
        today=date.today(),
    )
    dental = next((r for r in reminders if r.check.name == "Dental Cleaning & Check-up"), None)
    assert dental is not None
    assert not dental.overdue


def test_overdue_check_marked_correctly():
    """A check that was due 2 years ago should be marked overdue."""
    two_years_ago = date.today() - timedelta(days=730)
    reminders = get_due_checks(
        age=40,
        sex=Sex.FEMALE,
        last_done_map={"Dental Cleaning & Check-up": two_years_ago},
        today=date.today(),
    )
    dental = next((r for r in reminders if r.check.name == "Dental Cleaning & Check-up"), None)
    assert dental is not None
    assert dental.overdue
    assert dental.urgency == "overdue"
