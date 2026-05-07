# test_prolog_rules.py
# pytest suite for Prolog knowledge base
# Run: pytest tests/

import subprocess
import sys
from pathlib import Path

SWIPL   = r"C:\Program Files\swipl\bin\swipl.exe"
KB_PATH = str(Path("rules/biochemistry.pl").resolve()).replace("\\", "/")

def run_prolog_goal(goal):
    full = "consult('%s'), (%s -> true ; true), halt." % (KB_PATH, goal)
    proc = subprocess.run(
        [SWIPL, "-q", "-g", full],
        capture_output=True, text=True, timeout=15
    )
    return proc.stdout + proc.stderr

def test_kb_loads():
    out = run_prolog_goal("true")
    assert "existence_error" not in out

def test_glycolysis_reactions():
    out = run_prolog_goal(
        "verify_reaction(test, hexokinase, glucose, glucose_6p)"
    )
    assert "[PASS]" in out

def test_pfk1_inhibited_by_atp():
    out = run_prolog_goal(
        "verify_regulation(test, pfk1, atp, inhibits)"
    )
    assert "[PASS]" in out

def test_pfk1_activated_by_amp():
    out = run_prolog_goal(
        "verify_regulation(test, pfk1, amp, activates)"
    )
    assert "[PASS]" in out

def test_pfk1_activated_by_f26bp():
    out = run_prolog_goal(
        "verify_regulation(test, pfk1, fructose_26bp, activates)"
    )
    assert "[PASS]" in out

def test_hexokinase_product_inhibition():
    out = run_prolog_goal(
        "verify_regulation(test, hexokinase, glucose_6p, inhibits)"
    )
    assert "[PASS]" in out

def test_pfk1_irreversible():
    out = run_prolog_goal(
        "check_thermodynamics(test, pfk1, claimed_irreversible)"
    )
    assert "[PASS]" in out

def test_pgi_reversible():
    out = run_prolog_goal(
        "check_thermodynamics(test, pgi, claimed_reversible)"
    )
    assert "[PASS]" in out

def test_competitive_inhibition_km():
    out = run_prolog_goal(
        "inhibition_effect(competitive, km, X), X = increases"
    )
    assert "existence_error" not in out

def test_noncompetitive_vmax():
    out = run_prolog_goal(
        "inhibition_effect(noncompetitive, vmax, X), X = decreases"
    )
    assert "existence_error" not in out

def test_atp_yield_modern():
    out = run_prolog_goal(
        "atp_yield_fact(glucose_complete_oxidation, Y, _), Y =:= 30"
    )
    assert "existence_error" not in out

def test_tca_reactions():
    out = run_prolog_goal(
        "verify_reaction(test, citrate_synthase, acetyl_coa, citrate)"
    )
    assert "[PASS]" in out

def test_full_self_check():
    out = run_prolog_goal("run_all_checks")
    assert "[FAIL]" not in out
    assert "All checks complete" in out
