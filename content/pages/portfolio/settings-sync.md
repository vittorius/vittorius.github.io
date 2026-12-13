+++
title = "Settings Sync"
path = "portfolio/settings-sync"
weight = 1
template = "portfolio-case.html"
description = "A Zed extension that keeps editor settings in sync across machines using a GitHub Gist."

[extra]
kind = "Open source"
tags = ["Rust", "Zed", "GitHub API", "Tokio", "Tower"]
layout = "sync"
link = "https://github.com/vittorius/zed-settings-sync"
link_label = "View repository"
+++

I wanted the same settings on every machine where I use [Zed](https://zed.dev/). Other developers had been asking for [settings sync](https://github.com/zed-industries/zed/discussions/6569) since 2023.

## How do you sync a file you can’t watch?

Zed didn’t have built-in cloud sync. I wanted to add it without changing the editor itself, but the extension API didn’t expose a way to watch my settings file for changes.

## A file watcher inside a language server

I took an idea from the [Discord Presence extension](https://zed.dev/extensions/discord-presence) and put the file watcher in a language server. When I save my settings, the watcher signals a background task running on Tokio, which sends the updated file to a GitHub Gist.

[![Sequence diagram showing how Zed, the synchronization task, and the GitHub API exchange settings](/pages/portfolio/settings-sync-architecture.png)](/pages/portfolio/settings-sync-architecture.png)

## My settings follow me between machines

I can now change a setting once and use it across my machines. Despite the Zed team’s [decision to decline the extension for the official registry](https://github.com/zed-industries/extensions/pull/4557) because of the workaround, I use it every day, and the open-source project has earned 30+ GitHub stars.

### Demo

{{ portfolio_demo(video="oFc3hda-fiQ", poster="settings-sync-demo.png", name="Settings Sync") }}
