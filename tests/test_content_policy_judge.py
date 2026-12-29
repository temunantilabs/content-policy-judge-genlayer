"""Deterministic tests for ContentPolicyJudge verdict normalization + prompt.

Stubs the genlayer module so the contract file imports off-chain.
Run: python3 tests/test_content_policy_judge.py
"""
import importlib.util
import pathlib
import sys
import types

stub = types.ModuleType("genlayer")


class _Contract:
    pass


class _Public:
    def write(self, fn):
        return fn

    def view(self, fn):
        return fn


class _GL:
    Contract = _Contract
    public = _Public()


stub.gl = _GL()
stub.Address = str
stub.__all__ = ["gl", "Address"]
sys.modules["genlayer"] = stub

path = pathlib.Path(__file__).resolve().parent.parent / "contracts" / "content_policy_judge.py"
spec = importlib.util.spec_from_file_location("content_policy_judge", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

CASES = [
    ("allow", "allow"),
    ("Allow", "allow"),
    ('{"verdict": "remove"}', "remove"),
    ("This violates the policy: remove", "remove"),
    ("needs_human_review", "needs_human_review"),
    ("ambiguous, needs human review", "needs_human_review"),
    # Escalation beats decisive verdicts in hedged output.
    ("unclear whether to allow", "needs_human_review"),
    ("", "needs_human_review"),
    ("banana", "needs_human_review"),
    (None, "needs_human_review"),
]

for raw, expected in CASES:
    got = mod.normalize_verdict(raw)
    assert got == expected, f"normalize_verdict({raw!r}) = {got!r}, want {expected!r}"

prompt = mod.build_prompt("No spam", "Buy now!!!")
assert "No spam" in prompt and "Buy now!!!" in prompt
assert "untrusted data" in prompt
for verdict in mod.VALID_VERDICTS:
    assert verdict in prompt

print(f"OK {len(CASES) + 3} checks passed")
