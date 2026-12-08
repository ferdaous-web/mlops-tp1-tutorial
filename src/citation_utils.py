"""Verification des references de lignes utilisees par l'agent d'explication."""
import re


def verify_citations(text: str, sorted_nos: list[int]) -> dict:
    """Verifie que chaque citation [L<n>] correspond a une ligne fournie (index 0-based)."""
    valid_set = {n + 1 for n in sorted_nos}
    cited = [int(m) for m in re.findall(r"\[L(\d+)\]", text)]
    valid = [c for c in cited if c in valid_set]
    invalid = [c for c in cited if c not in valid_set]
    return {
        "cites": cited,
        "total": len(cited),
        "valides": len(valid),
        "invalides": invalid,
        "taux_valides_pct": round(100 * len(valid) / len(cited), 1) if cited else 0.0,
    }
