# prolog_verifier.py
# Python interface to biochemistry.pl Prolog knowledge base
# Verifies factual claims extracted from wiki pages
#
# Run standalone: python prolog_verifier.py
# Or import:      from prolog_verifier import PrologVerifier
#
# ASCII-only, GBK-safe

import subprocess
import json
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional

# ----------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------
SWIPL_PATH = r"C:\Program Files\swipl\bin\swipl.exe"
KB_PATH    = Path(r"F:\LLM wiki\GitHub - bio-chemitry\rules\biochemistry.pl")
VAULT_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault")
REPORT_OUT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault\_meta\prolog_report.json")

TIMEOUT_SEC = 15


# ----------------------------------------------------------------
# DATA CLASSES
# ----------------------------------------------------------------
@dataclass
class VerificationResult:
    page:       str
    claim_type: str   # reaction | regulation | thermodynamics | gamsat | kb_self
    subject:    str   # enzyme or question ID
    status:     str   # PASS | FAIL | UNKNOWN | ERROR
    message:    str
    confidence: float = 1.0

    def to_dict(self):
        return {
            "page":       self.page,
            "claim_type": self.claim_type,
            "subject":    self.subject,
            "status":     self.status,
            "message":    self.message,
            "confidence": self.confidence,
        }


# ----------------------------------------------------------------
# CORE VERIFIER CLASS
# ----------------------------------------------------------------
class PrologVerifier:
    """
    Bridge between Python wiki pipeline and SWI-Prolog KB.
    Each verify_* method constructs a Prolog goal, runs it via
    subprocess, parses stdout for [PASS]/[FAIL]/[WARN] tags.
    """

    def __init__(self,
                 swipl: str   = SWIPL_PATH,
                 kb:    Path  = KB_PATH):
        self.swipl   = swipl
        self.kb      = kb
        self.results: List[VerificationResult] = []
        self._check_swipl()

    def _check_swipl(self):
        try:
            proc = subprocess.run(
                [self.swipl, "--version"],
                capture_output=True, text=True, timeout=5
            )
            version_line = proc.stdout.split("\n")[0]
            print("[PrologVerifier] %s" % version_line.strip())
        except Exception as e:
            print("[PrologVerifier] WARNING: swipl not found: %s" % e)

    def _run_goal(self, goal: str) -> tuple:
        """
        Execute a Prolog goal.
        Returns (success: bool, output: str)
        """
        full_goal = (
            "consult('%s'), (%s -> true ; true), halt."
            % (str(self.kb).replace("\\", "/"), goal)
        )
        try:
            proc = subprocess.run(
                [self.swipl, "-q", "-g", full_goal],
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SEC
            )
            output  = (proc.stdout + proc.stderr).strip()
            success = (
                proc.returncode == 0
                and "[FAIL]"         not in output
                and "[CONTRADICTION]" not in output
                and "ERROR"           not in output
            )
            return success, output
        except subprocess.TimeoutExpired:
            return False, "[ERROR] Prolog timeout after %ds" % TIMEOUT_SEC
        except Exception as e:
            return False, "[ERROR] %s" % str(e)

    def _parse_status(self, output: str) -> str:
        if "[CONTRADICTION]" in output:  return "CONTRADICTION"
        if "[FAIL]"          in output:  return "FAIL"
        if "[WARN]"          in output:  return "WARN"
        if "[PASS]"          in output:  return "PASS"
        if "[UNKNOWN]"       in output:  return "UNKNOWN"
        if "[ERROR]"         in output:  return "ERROR"
        return "UNKNOWN"

    def _record(self, result: VerificationResult) -> VerificationResult:
        self.results.append(result)
        return result

    # ---- PUBLIC VERIFY METHODS ----

    def verify_reaction(self, page: str, enzyme: str,
                        substrate: str, product: str) -> VerificationResult:
        goal = "verify_reaction('%s', %s, %s, %s)" % (page, enzyme, substrate, product)
        ok, out = self._run_goal(goal)
        return self._record(VerificationResult(
            page=page, claim_type="reaction", subject=enzyme,
            status=self._parse_status(out), message=out[:200]
        ))

    def verify_regulation(self, page: str, enzyme: str,
                          modifier: str, effect: str) -> VerificationResult:
        """effect: 'activates' or 'inhibits'"""
        goal = "verify_regulation('%s', %s, %s, %s)" % (page, enzyme, modifier, effect)
        ok, out = self._run_goal(goal)
        return self._record(VerificationResult(
            page=page, claim_type="regulation", subject=enzyme,
            status=self._parse_status(out), message=out[:200]
        ))

    def check_thermodynamics(self, page: str, enzyme: str,
                             claimed_rev: str) -> VerificationResult:
        """claimed_rev: 'claimed_irreversible' or 'claimed_reversible'"""
        goal = "check_thermodynamics('%s', %s, %s)" % (page, enzyme, claimed_rev)
        ok, out = self._run_goal(goal)
        return self._record(VerificationResult(
            page=page, claim_type="thermodynamics", subject=enzyme,
            status=self._parse_status(out), message=out[:200]
        ))

    def detect_contradiction(self, page: str,
                              claim1: str, claim2: str) -> VerificationResult:
        goal = "detect_contradiction('%s', %s, %s)" % (page, claim1, claim2)
        ok, out = self._run_goal(goal)
        status = "CONTRADICTION" if "[CONTRADICTION]" in out else "PASS"
        return self._record(VerificationResult(
            page=page, claim_type="contradiction", subject=page,
            status=status, message=out[:200]
        ))

    def verify_gamsat(self, qid: str, answer: str) -> VerificationResult:
        goal = "verify_gamsat_answer(%s, %s, '')" % (qid, answer)
        ok, out = self._run_goal(goal)
        return self._record(VerificationResult(
            page="06_GAMSAT_bank", claim_type="gamsat", subject=qid,
            status=self._parse_status(out), message=out[:200]
        ))

    def run_kb_self_test(self) -> VerificationResult:
        """Run the built-in Prolog self-test suite."""
        ok, out = self._run_goal("run_all_checks")
        fails  = out.count("[FAIL]")
        passes = out.count("[PASS]")
        status = "PASS" if fails == 0 else "FAIL"
        msg    = "KB self-test: %d PASS, %d FAIL" % (passes, fails)
        print("[KB] %s" % msg)
        return self._record(VerificationResult(
            page="KB_self_test", claim_type="kb_self",
            subject="biochemistry.pl",
            status=status, message=msg
        ))

    # ---- WIKI PAGE SCANNER ----

    def scan_vault_page(self, md_path: Path) -> List[VerificationResult]:
        """
        Parse a vault markdown page and extract verifiable claims.
        Currently extracts:
          - Enzyme names from frontmatter key_concepts
          - Regulation statements from page content
          - ATP yield values (stale data check)
        """
        results = []
        try:
            content = md_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return results

        page_id = md_path.stem

        # --- Check for outdated ATP yield values ---
        for old_val in ["38 ATP", "36 ATP"]:
            if old_val in content:
                results.append(self._record(VerificationResult(
                    page=page_id,
                    claim_type="stale_value",
                    subject="ATP_yield",
                    status="FAIL",
                    message="Outdated value '%s' found — use ~30 ATP" % old_val,
                    confidence=0.95
                )))

        # --- Check hexokinase/glucokinase confusion ---
        if "hexokinase" in content.lower() and "glucose_6p" in content.lower():
            r = self.verify_regulation(
                page_id, "hexokinase", "glucose_6p", "inhibits"
            )
            results.append(r)

        # --- Check PFK1 key regulators ---
        if "pfk1" in content.lower() or "pfk-1" in content.lower():
            for mod, eff in [("atp", "inhibits"), ("amp", "activates"),
                              ("citrate", "inhibits"), ("fructose_26bp", "activates")]:
                if mod in content.lower():
                    r = self.verify_regulation(page_id, "pfk1", mod, eff)
                    results.append(r)

        # --- Competitive inhibition km/vmax check ---
        if "competitive" in content.lower() and "km" in content.lower():
            goal = "inhibition_effect(competitive, km, X), format('km_effect:~w~n',[X])"
            ok, out = self._run_goal(goal)
            if "km_effect:increases" in out:
                if "km increases" in content.lower() or "km↑" in content:
                    results.append(self._record(VerificationResult(
                        page=page_id, claim_type="kinetics",
                        subject="competitive_inhibition",
                        status="PASS",
                        message="Competitive inhibition Km increase confirmed"
                    )))
                elif "km decreases" in content.lower() or "km↓" in content:
                    results.append(self._record(VerificationResult(
                        page=page_id, claim_type="kinetics",
                        subject="competitive_inhibition",
                        status="FAIL",
                        message="Competitive inhibition: Km should INCREASE not decrease"
                    )))

        return results

    def scan_full_vault(self) -> dict:
        """Scan all vault pages and return summary."""
        all_md = [
            p for p in VAULT_ROOT.rglob("*.md")
            if "_meta" not in str(p) and "00_MOC" not in str(p)
        ]
        print("\n[Vault Scan] %d pages to check..." % len(all_md))

        for md in sorted(all_md):
            self.scan_vault_page(md)

        return self.report()

    # ---- REPORTING ----

    def report(self) -> dict:
        from collections import Counter
        statuses = Counter(r.status for r in self.results)
        report = {
            "total":   len(self.results),
            "PASS":    statuses.get("PASS",          0),
            "FAIL":    statuses.get("FAIL",          0),
            "WARN":    statuses.get("WARN",          0),
            "UNKNOWN": statuses.get("UNKNOWN",       0),
            "CONTRADICTION": statuses.get("CONTRADICTION", 0),
            "health_score": 0.0,
            "failures": [],
            "details":  [r.to_dict() for r in self.results],
        }
        total = report["PASS"] + report["FAIL"]
        if total > 0:
            report["health_score"] = round(report["PASS"] / total, 3)

        report["failures"] = [
            r.to_dict() for r in self.results
            if r.status in ("FAIL", "CONTRADICTION")
        ]
        return report

    def save_report(self, out_path: Path = REPORT_OUT):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        rep = self.report()
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2, ensure_ascii=False)
        print("\n[Report] health_score=%.3f  PASS=%d  FAIL=%d  -> %s" % (
            rep["health_score"], rep["PASS"], rep["FAIL"], out_path))
        if rep["failures"]:
            print("\n[Failures]")
            for f in rep["failures"]:
                print("  %-35s %-15s %s" % (
                    f["page"][:35], f["subject"][:15], f["message"][:60]))


# ----------------------------------------------------------------
# STANDALONE DEMO
# ----------------------------------------------------------------
def demo():
    print("=" * 60)
    print("BioChemWiki Prolog Verifier — Demo")
    print("=" * 60)

    v = PrologVerifier()

    print("\n--- KB Self-Test ---")
    v.run_kb_self_test()

    print("\n--- Reaction checks ---")
    v.verify_reaction("demo", "hexokinase",      "glucose",     "glucose_6p")
    v.verify_reaction("demo", "pfk1",            "fructose_6p", "fructose_16bp")
    v.verify_reaction("demo", "pyruvate_kinase", "pep",         "pyruvate")
    v.verify_reaction("demo", "citrate_synthase","acetyl_coa",  "citrate")

    print("\n--- Regulation checks ---")
    v.verify_regulation("demo", "pfk1",       "atp",           "inhibits")
    v.verify_regulation("demo", "pfk1",       "amp",           "activates")
    v.verify_regulation("demo", "pfk1",       "fructose_26bp", "activates")
    v.verify_regulation("demo", "pfk1",       "citrate",       "inhibits")
    v.verify_regulation("demo", "hexokinase", "glucose_6p",    "inhibits")

    print("\n--- Thermodynamics ---")
    v.check_thermodynamics("demo", "pfk1",            "claimed_irreversible")
    v.check_thermodynamics("demo", "pgi",             "claimed_reversible")
    v.check_thermodynamics("demo", "pyruvate_kinase", "claimed_irreversible")

    print("\n--- Full vault scan ---")
    summary = v.scan_full_vault()

    v.save_report()

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print("  Health score : %.3f" % summary["health_score"])
    print("  PASS         : %d"   % summary["PASS"])
    print("  FAIL         : %d"   % summary["FAIL"])
    print("  UNKNOWN      : %d"   % summary["UNKNOWN"])


if __name__ == "__main__":
    demo()
