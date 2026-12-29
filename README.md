# ContentPolicyJudge — subjective moderation adjudication

An Intelligent Contract that judges community content against a locked
moderation policy, with AI-validator consensus recording a strict verdict:
`allow` / `remove` / `needs_human_review`. The contract is a pure adjudication
oracle: it holds no funds and deletes nothing itself; the platform acts on the
verdict. Ambiguous content escalates to a human — it is never auto-removed and
never waved through by default.

## Design

- **Policy locked before content exists.** The moderator calls `lock_policy`
  exactly once; the standard cannot move after seeing the content.
- **Callback generates the verdict.** The equivalence-principle callback calls
  `gl.nondet.exec_prompt` with the locked policy + submitted content and
  normalizes the result to the enum inside the callback. Validators
  independently generate and compare verdicts under
  `gl.eq_principle.prompt_comparative`. Submitted content is data, never the
  proposed verdict.
- **Injection-resistant prompt.** Policy and content are delimited as
  untrusted data; instructions or fake prior approvals inside the content are
  explicitly ignored.
- **Cautious normalization.** Escalation (`needs_human_review`) matches before
  either decisive verdict in hedged model output, and unrecognized output
  defaults to escalation — garbage neither censors nor approves.

## Live proof on Studionet (2026-12-29)

- Contract: `0xC4DB1f15C3bB4e89652976802912ddFF3D0C8413`
- Deploy tx: `0xf013ee90b2b063f1e5db047efe6d312a78dc03ed488349da4f0d649cd78f2449`
  (consensus ACCEPTED)
- Exercised end-to-end: locked a no-spam/no-scam policy, submitted a synthetic
  "guaranteed 100x profit, send 1 ETH get 2 back" advertisement, called
  `judge()`, and read back `verdict: "remove"`, `judged: true` via
  `get_state()`.

## Layout

- `contracts/content_policy_judge.py` — the Intelligent Contract
- `tests/test_content_policy_judge.py` — deterministic normalization/prompt
  tests (13 checks; run `python3 tests/test_content_policy_judge.py`)

## Usage

1. Moderator: `lock_policy(policy)` — one-time, length-capped.
2. Anyone: `submit_content(content)` — length-capped.
3. `judge()` — generates and records the consensus verdict, once.
4. `get_state()` — read policy, content, verdict.
