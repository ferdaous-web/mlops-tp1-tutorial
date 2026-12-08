"""Tests du contrôle des citations de lignes par l'agent."""
from src.citation_utils import verify_citations


def test_all_citations_are_valid():
    result = verify_citations("Anomalie observée [L1] et confirmée [L3].", [0, 2, 4])
    assert result["cites"] == [1, 3]
    assert result["valides"] == 2
    assert result["invalides"] == []
    assert result["taux_valides_pct"] == 100.0


def test_invalid_citations_are_reported():
    result = verify_citations("Preuves [L2], [L99] et [L0].", [0, 1, 2])
    assert result["valides"] == 1
    assert result["invalides"] == [99, 0]
    assert result["taux_valides_pct"] == 33.3


def test_text_without_citations_has_zero_rate():
    result = verify_citations("Aucune référence fournie.", [0, 1])
    assert result["total"] == 0
    assert result["taux_valides_pct"] == 0.0
