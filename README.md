# Issue Deliver Pack

Reusable Codex skills for delivering one authorized issue from qualification
through merge and verification.

## Adoption

Install or synchronize skills as sibling directories with their complete trees.
Choose one delivery workflow:

- **Policy-driven GitHub:** install `deliver-issue` and optionally
  `setup-issue-delivery`. Run `$setup-issue-delivery` once per consumer to create
  `docs/agents/issue-delivery.md`, then invoke `$deliver-issue` for exactly one
  approved issue. A repository with an existing valid policy needs only
  `deliver-issue`; `setup-issue-delivery` always requires it.
- **Matt-configured tracker:** install `deliver-issue-matt` plus Matt Pocock's
  model-invoked `tdd` and `code-review` skills. Configure
  `docs/agents/issue-tracker.md` and `docs/agents/triage-labels.md` through
  `setup-matt-pocock-skills`, then invoke `$deliver-issue-matt` for exactly one
  `ready-for-agent` issue.

Setup owns consumer policy; delivery owns execution. Consumer repositories
retain their architecture, validation, and tracker conventions.

## Structure

- `skills/setup-issue-delivery/`: initializes or updates the consumer policy.
- `skills/deliver-issue/`: executes the issue-delivery workflow.
- `skills/deliver-issue-matt/`: executes the Matt-configured issue-delivery workflow.
- `notices/issue-delivery-mit`: preserves the Pack's MIT notice.
- `pack.json`: declares the complete Managed Pack contract and closure.
- `scripts/validate.py`: dependency-free structural and pointer validation.

## Releases

`main` is the integration branch. Publish complete stable immutable releases
from reviewed `main` commits with tags named `pack-v<pack-version>`. Consumers
synchronize a named tag; published tags remain fixed.

## Development

Run the validation before proposing a change:

```sh
python3 scripts/validate.py
```

This repository is licensed under the [MIT License](LICENSE).
