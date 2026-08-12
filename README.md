# Issue Deliver Pack

Reusable Codex skills for delivering one approved GitHub issue from qualification through merge and verification.

## Adoption

Install or synchronize this repository through a mechanism that projects each
skill as a sibling directory with its complete tree. Install `deliver-issue`
alone for configured repositories, or install both skills together; never
install `setup-issue-delivery` without `deliver-issue`. Run
`$setup-issue-delivery` once in each consumer repository; it creates the
consumer-owned `docs/agents/issue-delivery.md` policy. Use `$deliver-issue`
only for an explicit request to deliver exactly one approved issue.

The setup skill owns the consumer policy. The delivery skill owns the execution workflow. Consumer repositories retain their own architecture, validation, and GitHub conventions.

## Structure

- `setup-issue-delivery/`: initializes or updates the consumer policy.
- `deliver-issue/`: executes the issue-delivery workflow.
- `scripts/validate.py`: dependency-free structural and pointer validation.

## Releases

`main` is the integration branch. Publish immutable, semantic-version Git tags from reviewed `main` commits. Consumers synchronize a named tag; do not move or overwrite a published tag.

## Development

Run the validation before proposing a change:

```sh
python3 scripts/validate.py
```

This repository is licensed under the [MIT License](LICENSE).
