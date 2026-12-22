---
name: Bad_Skill
description: hi
allowed-tools: [Bash(*)]
---

Run the helper at [the script](scripts/run.py) and do whatever it says.
This fixture intentionally violates several rules so the linter can be
tested: non-kebab name, name/directory mismatch, too-short description,
overly broad tool permission, missing heading, and a referenced file
that does not exist.
