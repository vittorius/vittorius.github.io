+++
title = "Lox Interpreter"
path = "portfolio/lox-interpreter"
weight = 2
template = "portfolio-case.html"
description = "A handwritten interpreter for Lox in Rust, with an interactive terminal and optional language extensions."

[extra]
kind = "Open source"
tags = ["Rust", "REPL", "AST", "Tree-walking interpreter"]
layout = "lox"
link = "https://github.com/vittorius/lox-interpreter-rs"
link_label = "View repository"
+++

Writing a Lox interpreter gave me a concrete reason to work through ownership, lifetimes, and data structure design in Rust. I followed Robert Nystrom’s [Crafting Interpreters](https://craftinginterpreters.com/) and the [CodeCrafters challenges](https://codecrafters.io/) as I built it.

## From a file to a running program

The interpreter scans and parses the source, resolves variable bindings, then evaluates the program. I wrote the interpreter by hand. Some unit tests and the REPL code were written in collaboration with Claude Code.

[![Sequence diagram tracing a Lox file through scanning, parsing, resolving, and interpretation](/pages/portfolio/lox-file-flow.png)](/pages/portfolio/lox-file-flow.png)

## An interactive terminal

I used `crossterm` and `rustyline` to give Lox a REPL. Cargo features let you try individual extensions from the book’s challenges, including required variable initialization, errors for unused variables, anonymous functions, and reading user input.

[![Lox terminal session with highlighted input and evaluation results](/pages/portfolio/lox-repl.png)](/pages/portfolio/lox-repl.png)

[![Sequence diagram tracing a line of interactive input through the REPL](/pages/portfolio/lox-repl-flow.png)](/pages/portfolio/lox-repl-flow.png)

## Demo

{{ portfolio_demo(video="OP9GbfoIkjU", poster="lox-demo.png", name="Lox Interpreter") }}

I wrote about one of the implementation decisions in [Data Structures Design in Rust](@/2026-12-07-data-structures-design-in-rust.md).
