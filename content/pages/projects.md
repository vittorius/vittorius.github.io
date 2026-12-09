+++
title = "Projects"
path = "projects"
aliases = ["pages/projects/"]
description = "Things Viktor Zahorodnii has built — side projects, experiments and open source work."
# No `date` — see the note in about.md.

[extra]
include_in_header = true
header_order = 1
+++

- {{ icon(name="rust", theme_aware=true) }}[Zed Settings Sync](https://github.com/vittorius/zed-settings-sync/):
  a settings sync extension for Zed editor that monitors changes in user
  settings files and syncs them into a Github Gist
- {{ icon(name="rust", theme_aware=true) }}[Lox interpreter](https://github.com/vittorius/lox-interpreter-rs/):
  a Lox interpreter written in Rust while following the
  ["Build your own Interpreter" Challenge](https://app.codecrafters.io/courses/interpreter/overview)
  at CodeCrafters that represents the interpreter part of the
  [Crafting Interpreters](https://craftinginterpreters.com/) book by Robert
  Nystrom.
- {{ icon(name="rust", theme_aware=true) }}["Build your own Claude Code" Challenge](https://github.com/vittorius/codecrafters-claude-code-rust):
  a Claude Code-like harness for an LLM that exhibits the main features of an AI
  coding assistant: agent loop, using skills, running scripts within skills,
  etc.
- {{ icon(name="rust", theme_aware=true) }}[Lunch voting bot](https://github.com/vittorius/lunch_voting_bot):
  a Telegram bot with several commands and voting functionality

## Open-source contributions

- {{ icon(name="rust", theme_aware=true) }}[Commit message editor history for Zed](https://github.com/zed-industries/zed/pull/67954):
  the history in the commit message editor text input with up/down arrow navigation,
  similar to what VS Code offers.
