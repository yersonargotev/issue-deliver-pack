# Agent guidance

- Treat each skill directory as a cohesive product surface; keep its workflow and its disclosed references together.
- Read the complete `SKILL.md` and every reference it explicitly reaches before changing that skill's behavior.
- Keep consumer-specific policy out of this pack. `setup-issue-delivery` writes the consumer-owned `docs/agents/issue-delivery.md` document.
- Use resolvable relative Markdown links or code-path pointers for bundle-owned references so `scripts/validate.py` can prove them.
- Run `python3 scripts/validate.py` after every documentation or skill change.
- Write source files, documentation, and commit messages in English.
