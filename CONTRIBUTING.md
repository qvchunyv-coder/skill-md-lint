# Contributing

Thanks for helping skill authors ship cleaner `SKILL.md` files.

- New checks need a case in `examples/bad-skill/SKILL.md` (or a new
  fixture) plus an assertion in `tests/test_lint.py`.
- False-positive reports are welcome: open an issue with the flagged
  `SKILL.md` snippet and why it should pass.
- Keep the linter dependency-free (Python standard library only) and
  offline. It must never execute the skill being checked.
- Run `python3 -m unittest discover -s tests -v` before opening a PR.
