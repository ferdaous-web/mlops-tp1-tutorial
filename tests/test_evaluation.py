"""Tests des métriques de classification binaire."""
import pytest
from src.evaluation_utils import compute_binary_metrics


def test_compute_binary_metrics_returns_expected_values():
    result = compute_binary_metrics([0, 0, 1, 1], [0, 1, 1, 0], [0.1, 0.8, 0.9, 0.2])
    assert result["precision"] == pytest.approx(0.5)
    assert result["recall"] == pytest.approx(0.5)
    assert result["f1"] == pytest.approx(0.5)
    assert result["pr_auc"] == pytest.approx(1.0)
    assert (result["tn"], result["fp"], result["fn"], result["tp"]) == (1, 1, 1, 1)


def test_compute_binary_metrics_rejects_different_lengths():
    with pytest.raises(ValueError, match="meme longueur"):
        compute_binary_metrics([0, 1], [0], [0.1, 0.9])


def test_compute_binary_metrics_rejects_empty_inputs():
    with pytest.raises(ValueError, match="vides"):
        compute_binary_metrics([], [], [])


def test_compute_binary_metrics_handles_no_predicted_anomalies():
    result = compute_binary_metrics([0, 1], [0, 0], [0.2, 0.8])
    assert result["precision"] == 0.0
    assert result["recall"] == 0.0
    assert result["f1"] == 0.0
