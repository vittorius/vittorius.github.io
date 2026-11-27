+++
title = "Data Structures Design in Rust"
date = 2026-08-27
description = "References, owned values, smart pointers: the not-so-easy-choice"

[taxonomies]
tags = ["rust"]
categories = ["Rust"]
+++

## Intro

From the very beginning of their journey with Rust, newcomers often confused
when they discover there are two large categories of data types: owning and
referencing ones. One (in)famous example could be `&str` vs `String` - there are
not so many modern languages with 2 different types for strings. When to use
what? And what kinds of types to include into our own data structures?

Tutorials for beginners
[tend to suggest](https://corrode.dev/blog/flattening-rusts-learning-curve/#baby-steps)
using owned data types (e.g. String) and `.clone()`-ing liberally. Even
experienced Rust developers recommend to avoid structs with generic lifetime
parameters if possible. But, always owning and cloning heap-allocated values is
both inefficient and even not always needed by a particular algorithm that uses
such a data structure. On the other hand, it becomes not so hard to use
lifetime-parameterized data structures if we develop the thinking approach and
the set of patterns to apply.

<!-- prettier-ignore -->
> [!NOTE]
> Throughout this article, I call structures that own their fields' data
> "owning data structures" (`struct S { field: String }`), and the ones that hold
> references "referring data structures" (`struct R<'a> { field: &'a str }`).

## Case study: an interpreter

Recently, I've been working on an interpreter for the Lox programming language
following the famous book
["Crafting Interpreters"](https://craftinginterpreters.com/) by Robert Nystrom
with the help of the great [CodeCrafters](https://codecrafters.io/) platform.
This exercise gave me a lot of practical experience designing Rust data
structures, because you work with data a lot there: scan tokens from the source
file, build the parse tree, store the values of variables in some kind of
environment, and so on. Even more peculiar detail is that the initial code for
the interpreter is written in Java. This makes you constantly stretch your brain
to do the conversion between a garbage-collected design (thinking about "what"
your data contains) and the Rust's one (also, "how" your data is stored and its
lifecycle).

During this exercise, I was in search of a the mental model that will help me
decide whether I should create an owning or a referring data structure. I think
I've found one and it proved itself working on a couple of projects of mine. I
hope that it may be useful for you as well.

## It starts with an algorithm

Rust is different from garbage-collected languages not only in terms of memory
management but also in terms of thinking: it makes a developer always think
about:

- where (or by whom) a value is allocated
- who (or what piece of data) owns it
- how long it lives
- and how it is transferred from one owner to another

Obviously enough, the details are dictated by the flow of the data, or put
another way, by the exact algorithm you're implementing. So the first piece of
our thinking pattern puzzle: don't start designing from data structures, start
from the logic itself. How's the data gets created, how is circulates, when it
is disposed.

### An example from the interpreter

The question of whether an interpreter should support REPL has become a true
surprise to me from the data design point of view. When I just followed along
the challenge step by step, test Lox code samples were supplied by the platform
in the form of `.lox` text files. Fair enough. But hey, what is an interpreted
language without a true REPL where you can poke around and break things! Well,
it turned out that I need to redesign my
[environment](https://craftinginterpreters.com/statements-and-state.html#environments)
entirely, the data structure that holds all variable bindings that are declared
during the interpreter session… :sweat:

When your interpreter parses the source file and then executes its statements,
the source code outlives all other pieces of data that your program allocates,
including the top-level environments and its child environments. This fact
allows us to exploit a brilliant idea: we allocate once, when we parse the
source and split it into tokens, and only refer to the allocated data from all
later stages of the execution. Having this in mind, we can design our
environment in the following way:

```rust
pub struct Environment<'a> {
    values: HashMap<&'a str, Value>,
}

impl<'a> Environment<'a> {
    pub fn new() -> Self {
        Self {
            values: HashMap::new(),
        }
    }

    pub fn define(&mut self, name: &Token<'a>, value: Value) {
        self.values.insert(name.lexeme, value);
    }

    pub fn get(&self, name: &Token<'a>) -> Option<&Value> {
        self.values.get(name.lexeme)
    }
}
```

See, each binding name is represented as `&'a str` where `'a` is the lifetime of
the source code read into memory and allocated as a `String`. The same design
decision applies naturally to all data structures that derive from the parsed
source, namely, literals and tokens:

```rust
#[derive(Debug, Copy, Clone)]
pub enum Literal<'a> {
    Str(&'a str),
    Num(f64),
    Bool(bool),
    Nil,
}

#[derive(Debug, Clone, Copy)]
pub struct Token<'a> {
    pub token_type: TokenType,
    pub lexeme: &'a str,
    pub literal: Option<Literal<'a>>,
    pub line: usize,
}
```

<!-- prettier-ignore -->
> [!NOTE]
> By the way, here you can see an example of the "lifetime virus": once you've
> specified a reference as a struct field, it should have a lifetime annotation.
> Which eventually propagates up the field/data nesting "stack". In our case
> it's source code → literals → tokens → values. For programs that
> naturally imply recursive or deeply nested data structures this effectively
> turns into a nightmare. You have been warned. An alternative approach for Rust
> in such a case could be to use spans that cover selected portions of a
> contiguous data blob with integer indices. The Rust compiler
> [does that](https://rustc-dev-guide.rust-lang.org/diagnostics.html#span), for
> example. But that a long story for another time.

<!-- TODO:  Values are in this  (because our interpreter is tree-walking, that means it interprets the parsed source code directly). -->

---

## Structure

- introduction
  -

- it all starts with the algorithm
  - (?)
  - algorithm dictates the flow of your data:
    - where it comes from or, more precisely, how it's allocated, where and when
      it flows (is moved?)
    - what produces it and what consumes it
    - for how the derived data lives compared to the source data it was produced
      from
  - let's talk about all of these {categories? ideas? what?} in detail

- Produced vs consumed data structures (Expr with Box-ed Expr children vs Token
  with &'a str)
  - Produced data structures own their values by default (Value, because of
    concatenation, arithmetic operations, etc.)
  - Consumed data structures hold references by default (Expr). "If I don't
    build the data, don't allocate it, the reference is enough".

- Thinking in (relative) data lifetimes
  - if you have a derived data structure that will surely live shorter than its
    source data, then it's a very good candidate for a referential data
    structure. (example with the Resolver)
  - an interesting case: one-pass interpreter (everything below the source
    String allocation is within its lifetime so every data structure down the
    line, including the Environment and event Tokens is made referential) vs
    REPL (when you understand that the environment must outlive each new source
    line interpreted after every Enter hit)
  - advanced approach: arena or a dedicated string interner. "Outsource" the
    ownership to an extracted data structure that will own all the Strings (or
    your use-case data structures that have to be allocated massively during the
    program execution) that lives throughout the entire program run time. Make
    all other data structures refer to the data pieces stored in such a storage.
    But, it won't a magical wand that will always help :) See the next section
    below.

- The rabbit hole
  - Things start to get difficult when you need to pass down a referential data
    structure down below a long call graph, for instance, in a recursive
    algorithm like the recursive descent parser in our interpreter. (present the
    example with Env<'a> param sending down the callstack). Lifetime annotations
    and "dependencies" on a concrete lifetime pollutes all the function
    signatures down the callstack.
  - This brings even more issues if (for instance, because of a particular
    algorithm, like the Visitor pattern implementation (TODO: reference to a
    concrete file on Github)), you have to make method receivers depend on that
    concrete lifetime of the referential data structure in the argument
    (`&'a self` or `&'a mut self`). `&'a mut self` is the true archenemy of a
    Rustacean. If you have a method with the `&mut self` receiver - say goodbye
    to even calling other mutator methods inside it! You can have only one mut
    reference at a time, remember? In the same fashion, Rust will relieve you
    from loops that refer to `self` - because every loop iteration is considered
    a separate mutable borrow.
  - If you have to pass a mutable reference to such a referential struct down
    the call graph, you'll find out (the hard way) that `mut` references are not
    covariant (compiler does not extend or shrink their lifetimes) and you
    should expect "lifetime may not live long enough" errors in much more cases

- TODO Self-referential data structures
  - unfortunately, lifetimes in Rust are pretty restricted and work well in a
    limited set of case. Also, they don't allow to define self-referential data
    structures.

- TODO: sort out the brainstorming from the UpNote
  <https://getupnote.com/share/notes/frcg7yksiTVMYE3OebBC3xrY4Vi1/01a125b8-2442-709f-99fb-10daec957d9a>
