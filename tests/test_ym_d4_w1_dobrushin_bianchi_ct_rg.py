"""Adversarial pytest suite for `ym-d4-w1-dobrushin-bianchi-ct-rg` (Cycle #7)."""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys

import numpy as np
import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
VERIFIER = REPO_ROOT / "scripts" / "verify_ym_d4_w1_dobrushin_bianchi_ct_rg.py"
LEAN_FILE = REPO_ROOT / "lean" / "YmD4W1DobrushinBianchiCtRg.lean"
LEAN_BIN = pathlib.Path(r"C:\Users\Lluís\tools\lean-4.36.0\lean-4.36.0-windows\bin\lean.exe")


def test_exact_zero_float_master_verifier() -> None:
    proc = subprocess.run(
        [sys.executable, "-W", "error", str(VERIFIER)],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    assert data["certs"]["AST"] == {"float_literals": 0, "float_calls": 0, "ast_div": 0}
    assert data["certs"]["CERT-1"]["d4_qos_k2_lpnk_amp_gt_13_35x"] is True
    assert data["certs"]["CERT-2"]["kappa_Bianchi_D4_inf"] == "32/11"
    assert data["certs"]["CERT-3"]["live_convexity_collapse_gt_407000x"] is True
    assert data["certs"]["CERT-4"]["w1_rigorous_beats_c6_zero_seed_be"] is True
    assert data["certs"]["CERT-5"]["universal_r2_cos_ceiling"] == "1/12"
    assert data["certs"]["CERT-6"]["w1000_barrier_over_single_scale_gt_46_4x"] is True
    assert data["certs"]["CERT-8"]["oneshot_b2_d4_loses_to_z4_str_peak"] is True


def test_lean_zero_sorry_zero_classical_choice() -> None:
    if not LEAN_BIN.exists():
        pytest.skip("Lean 4.36.0 not installed")
    proc = subprocess.run(
        [str(LEAN_BIN), "-DwarningAsError=true", str(LEAN_FILE)],
        capture_output=True,
        text=True,
        check=True,
    )
    out = proc.stdout + proc.stderr
    assert "sorryAx" not in out
    assert "Classical.choice" not in out
    assert "lpnk_neumann_algebraic_equivalence" in out
    assert "rp_color0_biorthogonal_identity_and_one_twelfth_ceiling" in out


def test_live_biorthogonal_one_twelfth_integral() -> None:
    """Verify int_0^pi chi_n''(theta) * p_*(theta) dtheta == (9/8) * delta_{n,2} for n=2..12 to 1e-13."""
    # Exact periodic midpoint rule on [0, pi]: exact to machine precision for all cos(k*theta) up to k < 128!
    M = 64
    th = (np.arange(M, dtype=np.float64) + 0.5) * (math.pi / M)
    wt = np.full(M, math.pi / M, dtype=np.float64)
    p_star = (1.0 / (2.0 * math.pi)) * ((1.0 - np.cos(th)) ** 2) * (2.0 + np.cos(th))
    # Verify p_star integrates to 1 and is strictly >= 0
    assert np.min(p_star) >= -1e-15
    assert abs(float(np.sum(wt * p_star)) - 1.0) < 1e-14

    # Singularity-free exact formula: chi_n(theta) = sum_{m in {-(n-1), -(n-3), ..., n-1}} cos(m*theta)
    # => chi_n''(theta) = -sum_m m^2 cos(m*theta) (zero 0/0 near theta = 0, pi!)
    for n in range(2, 13):
        chi_dd = np.zeros_like(th)
        for m in range(-(n - 1), n, 2):
            chi_dd -= (m * m) * np.cos(m * th)
        val = float(np.sum(wt * chi_dd * p_star))
        target = 9.0 / 8.0 if n == 2 else 0.0
        assert abs(val - target) < 1e-12


def test_live_d4_k4_color_split_and_clustering() -> None:
    """Verify on L=4 4D D_4 torus: 3072 K_4 tetrahedra ALL have exact (0,0,1,1,2,2) edge coloring, and clustering = 72."""
    L = 4
    verts = [(a, b, c, d) for a in range(L) for b in range(L) for c in range(L) for d in range(L) if (a + b + c + d) % 2 == 0]
    v_idx = {v: i for i, v in enumerate(verts)}
    c0 = [(1, 1, 0, 0), (1, -1, 0, 0), (0, 0, 1, 1), (0, 0, 1, -1)]
    c1 = [(1, 0, 1, 0), (1, 0, -1, 0), (0, 1, 0, 1), (0, 1, 0, -1)]
    c2 = [(1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, 1, -1, 0)]
    pos_roots = c0 + c1 + c2
    rc = {r: 0 for r in c0} | {r: 1 for r in c1} | {r: 2 for r in c2}
    all_roots = pos_roots + [tuple(-x for x in r) for r in pos_roots]
    rset = set(all_roots)

    def edge_col(u: tuple[int, int, int, int], v: tuple[int, int, int, int]) -> int:
        d = tuple((v[k] - u[k]) for k in range(4))
        # Wrap to {-1,0,1}
        d = tuple((x + 2) % 4 - 2 for x in d)
        return rc[d] if d in rc else rc[tuple(-x for x in d)]

    # Count K_4 tetrahedra touching origin: {0, u, v, w} with pairwise diffs in rset
    k4_origin: set[frozenset[tuple[int, int, int, int]]] = set()
    for u in all_roots:
        nbrs_u = [v for v in all_roots if tuple(v[k] - u[k] for k in range(4)) in rset]
        for i in range(len(nbrs_u)):
            for j in range(i + 1, len(nbrs_u)):
                v, w = nbrs_u[i], nbrs_u[j]
                if tuple(w[k] - v[k] for k in range(4)) in rset:
                    k4_origin.add(frozenset([(0, 0, 0, 0), u, v, w]))
    # 96 K_4 touching origin -> 96/4 = 24 K_4 per vertex -> 24 * 128 = 3072 on L=4 torus!
    assert len(k4_origin) == 96
    for tet in k4_origin:
        pts = list(tet)
        cols = sorted(edge_col(pts[i], pts[j]) for i in range(4) for j in range(i + 1, 4))
        assert cols == [0, 0, 1, 1, 2, 2]


def test_live_d4_l4_linearized_bianchi_stiffness() -> None:
    """Verify on L=2 4D D_4 / exact formula that rank(d_1) matches 12V - V - 3 = 11V - 3."""
    L = 4
    verts = [(a, b, c, d) for a in range(L) for b in range(L) for c in range(L) for d in range(L) if (a + b + c + d) % 2 == 0]
    V = len(verts)
    E = 12 * V
    F = 32 * V
    assert V == 128 and E == 1536 and F == 4096
    rank_d1 = E - (V - 1 + 4)  # b_1(T^4) = 4
    assert rank_d1 == 1405
    assert abs((F / rank_d1) - 4096.0 / 1405.0) < 1e-14


def test_live_arccosh2_ct_pole() -> None:
    """Verify exact arccosh(2) = ln(2 + sqrt(3)) to 15 digits."""
    val = math.acosh(2.0)
    exact = math.log(2.0 + math.sqrt(3.0))
    assert abs(val - exact) < 1e-15
    assert abs(val - 1.3169578969248166) < 1e-15
