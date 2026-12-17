"""Unit tests for evaluation/metrics.py.

These run without API keys or network access. They pin the current
behaviour of each metric, including the edge cases the README discusses.
"""
import pytest

from evaluation.metrics import (
    anamnesis_completeness,
    hallucination_rate,
    retrieval_precision,
    retrieval_recall,
    triage_accuracy,
)


class TestTriageAccuracy:
    def test_all_correct(self):
        assert triage_accuracy(["CRITICAL", "ROUTINE"], ["CRITICAL", "ROUTINE"]) == 1.0

    def test_partial(self):
        assert triage_accuracy(["CRITICAL", "URGENT"], ["CRITICAL", "ROUTINE"]) == 0.5

    def test_empty_gold_returns_zero(self):
        assert triage_accuracy([], []) == 0.0

    def test_missing_predictions_count_as_wrong(self):
        assert triage_accuracy(["CRITICAL"], ["CRITICAL", "URGENT"]) == 0.5


class TestRetrieval:
    def test_precision(self):
        assert retrieval_precision(["a", "b", "c", "d"], ["a", "c"]) == 0.5

    def test_precision_empty_retrieved(self):
        assert retrieval_precision([], ["a"]) == 0.0

    def test_recall(self):
        assert retrieval_recall(["a"], ["a", "b"]) == 0.5

    def test_recall_no_relevant_is_one(self):
        assert retrieval_recall(["a"], []) == 1.0


class TestHallucinationRate:
    """Measures *field presence* of evidence_source, not factual support."""

    def test_empty_actions_returns_zero(self):
        assert hallucination_rate([]) == 0.0

    def test_counts_missing_and_blank_sources(self):
        actions = [
            {"evidence_source": "EHR lab 2025-03-01"},
            {"evidence_source": "   "},
            {"evidence_source": ""},
            {},
        ]
        assert hallucination_rate(actions) == pytest.approx(0.75)

    def test_none_source_is_unsupported(self):
        assert hallucination_rate([{"evidence_source": None}]) == 1.0


class TestAnamnesisCompleteness:
    def test_all_fields_filled(self):
        summary = {
            "chief_complaint": "dizziness",
            "recent_symptoms": ["fatigue"],
            "medication_adherence": "good",
            "lifestyle_factors": ["walks daily"],
            "family_history": ["hypertension"],
            "patient_concerns": ["falls"],
        }
        assert anamnesis_completeness(summary) == 1.0

    def test_not_reported_and_empty_do_not_count(self):
        summary = {
            "chief_complaint": "dizziness",
            "recent_symptoms": [],
            "medication_adherence": "NOT_REPORTED",
            "lifestyle_factors": {},
        }
        assert anamnesis_completeness(summary) == pytest.approx(1 / 6)

    def test_empty_summary(self):
        assert anamnesis_completeness({}) == 0.0
