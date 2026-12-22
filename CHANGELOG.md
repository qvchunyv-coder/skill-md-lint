# Changelog

## 0.1.0 - 2026-12-22

- Initial release: single-file, standard-library-only SKILL.md linter.
- Checks frontmatter presence/closure, kebab-case name matching the
  directory, description presence and length, non-empty body with a
  heading, referenced relative files, and overly broad `allowed-tools`.
- Text and JSON output, `--strict` mode, exit codes 0/1/2.
- Good and bad example skills, unit tests, CI workflow.
