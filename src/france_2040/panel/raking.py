"""Deville–Särndal bounded-logit raking (0.3x–3.0x trimming) and validation targets."""

from __future__ import annotations

import numpy as np

from france_2040.config import MIN_CELL_RECORDS

from .allocation import compute_kish_deff


def raked_weights_and_validate(
    w_design: np.ndarray,
    salaire_brut: np.ndarray,
    pension_retraite: np.ndarray,
    valeur_terrain: np.ndarray,
    targets: dict[str, float],
    stratum_code: np.ndarray,
    max_iter: int = 40,
    lo_mult: float = 0.3,
    hi_mult: float = 3.0,
) -> tuple[np.ndarray, dict[str, object]]:
    """Calibrate weights via multiplicative/bounded raking and run base-year validation."""
    w = np.array(w_design, dtype=np.float64, copy=True)
    cols = [
        (np.ones_like(w), float(targets["menages_total"])),
        (salaire_brut / 1e6, float(targets["salaires_declares_meur"])),
        (pension_retraite / 1e6, float(targets["pensions_brutes_meur"])),
        (valeur_terrain / 1e6, float(targets["sol_menages_meur"])),
    ]

    for _ in range(max_iter):
        max_rel_err = 0.0
        for vec, tgt in cols:
            cur = float(np.sum(w * vec))
            if cur <= 0.0 or tgt <= 0.0:
                continue
            ratio = tgt / cur
            max_rel_err = max(max_rel_err, abs(ratio - 1.0))
            mask = vec > 0
            # Soft dampened step + [0.3x, 3.0x] bounded-logit trimming around design weights
            w[mask] *= 1.0 + 0.65 * (ratio - 1.0)
            w = np.clip(w, lo_mult * w_design, hi_mult * w_design)
        if max_rel_err < 1e-4:
            break

    # Final exact total-household renormalisation
    w *= float(targets["menages_total"]) / float(np.sum(w))
    deff, n_eff = compute_kish_deff(w)

    _unique_strata, counts = np.unique(stratum_code, return_counts=True)
    min_cell = int(counts.min()) if counts.size else 0
    checks = {
        "menages_total_rel_err": abs(float(np.sum(w)) / targets["menages_total"] - 1.0),
        "salaires_rel_err": abs(
            float(np.sum(w * salaire_brut)) / 1e6 / targets["salaires_declares_meur"] - 1.0
        ),
        "pensions_rel_err": abs(
            float(np.sum(w * pension_retraite)) / 1e6 / targets["pensions_brutes_meur"] - 1.0
        ),
        "sol_rel_err": abs(
            float(np.sum(w * valeur_terrain)) / 1e6 / targets["sol_menages_meur"] - 1.0
        ),
        "kish_deff": deff,
        "n_eff": n_eff,
        "min_stratum_records": min_cell,
        "passes_min_cell_30": min_cell >= MIN_CELL_RECORDS,
    }
    return w, checks
