# skill-md-lint

**Lint your AI agent skill's `SKILL.md` before you publish it.**

Agent skills are discovered and loaded based on a small YAML frontmatter
block. A malformed name, a vague description, a missing referenced file, or
an overly broad tool permission can make a skill silently never trigger —
or trigger with far more access than it needs. `skill-md-lint` catches
those structural problems in one offline pass.

## Usage

```bash
git clone https://github.com/qvchunyv-coder/skill-md-lint.git
cd skill-md-lint

# Lint a skill directory (or a SKILL.md file directly)
python3 skill_md_lint.py path/to/my-skill

# Machine-readable output for CI
python3 skill_md_lint.py path/to/my-skill --json

# Treat warnings as failures
python3 skill_md_lint.py path/to/my-skill --strict
```

Exit codes: `0` = pass, `1` = errors found (or warnings under `--strict`),
`2` = usage error (no `SKILL.md` at the given path).

Try the bundled examples:

```bash
python3 skill_md_lint.py examples/good-skill   # passes
python3 skill_md_lint.py examples/bad-skill    # flagged, exit 1
```

## Checks

| Code | Level | What it catches |
| --- | --- | --- |
| FM001 | error | Frontmatter missing |
| FM002 | error | Frontmatter not closed |
| NAME001 | error | `name` field missing |
| NAME002 | error | `name` is not kebab-case |
| NAME003 | error | `name` does not match the directory name |
| DESC001 | error | `description` field missing |
| DESC002 | warning | `description` under 20 characters (too vague to trigger reliably) |
| DESC003 | warning | `description` over 1024 characters |
| BODY001 | error | Skill body is empty |
| BODY002 | warning | No Markdown heading in the body |
| REF001 | error | Referenced relative file does not exist |
| TOOL001 | warning | `allowed-tools` grants overly broad permission such as `Bash(*)` |

The linter uses only the Python standard library, runs offline, and never
executes the skill it checks.

## Limitations

This is a structural check, not a quality or safety review. It does not
judge whether instructions are correct, whether a description matches the
body, or whether bundled scripts are safe. Pair it with a source/provenance
review before installing third-party skills.

## Roadmap

- [ ] Lint a whole skills directory in one run
- [ ] Check `license` and `compatibility` fields against known values
- [ ] Warn on description/body keyword mismatch
- [ ] SARIF output for GitHub code scanning

## 中文说明

发布 AI Agent 技能之前，先用本工具自查 `SKILL.md` 的结构与规范：
frontmatter 是否完整闭合、`name` 是否为 kebab-case 且与目录名一致、
`description` 是否缺失/太短/太长、正文是否为空、引用的相对路径文件
是否存在、`allowed-tools` 是否给了 `Bash(*)` 这类过宽权限。
支持文本与 JSON 输出，`--strict` 时警告也算失败。纯标准库、离线运行，
不执行被检查的技能。

## License

MIT
