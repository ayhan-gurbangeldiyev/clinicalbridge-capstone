"""Schema validation tests (pydantic only, no LLM calls)."""
from datetime import datetime

import pytest
from pydantic import ValidationError

from schemas import RPMAlert, TriageDecision


def _alert(**overrides):
    data = dict(
        patient_id="SYN-001",
        timestamp=datetime(2026, 1, 1, 8, 0),
        device_type="blood_pressure_monitor",
        measured_values={"systolic": 182.0},
        alert_category="CRITICAL",
        baseline_thresholds={"systolic": (90.0, 140.0)},
    )
    data.update(overrides)
    return data


def test_rpm_alert_accepts_synthetic_alert():
    alert = RPMAlert(**_alert())
    assert alert.alert_category == "CRITICAL"


def test_rpm_alert_rejects_unknown_category():
    with pytest.raises(ValidationError):
        RPMAlert(**_alert(alert_category="SEVERE"))


def test_triage_decision_rejects_unknown_urgency():
    with pytest.raises(ValidationError):
        TriageDecision(
            patient_id="SYN-001",
            urgency="LOW",
            reasoning="",
            clinical_question="",
            ehr_query_params={},
            anamnesis_categories=[],
        )
