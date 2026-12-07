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
referential ones. One (in)famous example could be `&str` vs `String` - there are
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

Recently, I've been working on an
[interpreter](https://github.com/vittorius/lox-interpreter-rs) for the Lox
programming language following the famous book
["Crafting Interpreters"](https://craftinginterpreters.com/) by Robert Nystrom
with the help of the great [CodeCrafters](https://codecrafters.io/) platform.
This exercise gave me a lot of practical experience designing Rust data
structures, because you work with data a lot there. It scan tokens from the
source file, build the parse tree, store the values of variables in some kind of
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

## The lifetime of data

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
pub enum Literal<'a> {
    Str(&'a str),
    Num(f64),
    Bool(bool),
    Nil,
}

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

On the other hand, if you want to provide a persistent environment for a REPL,
your definitions **outlive** the source code they were interpreted from. Every
line of text you submit by hitting the Enter key gets disposed (in Rust terms,
dropped) immediately after the interpreter has processed it. And since I've
chosen this kind of design, I could not hold references to strings and values
from the initial source. I had to clone them into the environment that lives
longer than the disposed source:

```rust
#[derive(Debug, Clone)]
pub enum Literal {
    Str(String), // now, owned
    Num(f64),
    Bool(bool),
    Nil,
}

#[derive(Debug, Clone)]
pub struct Token {
    pub token_type: TokenType,
    pub lexeme: String, // now, owned
    pub literal: Option<Literal>,
    pub line: usize,
}

pub struct Environment {
    values: HashMap<String, Value>, // now, owned
    // ...skipped...
}
```

A counterexample could be the
[resolver](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/resolver.rs).
Resolver is used by the interpreter to reason about the source code structure
before the interpretation and enforce some whole-program constraints that cannot
be enforced per expression during the interpretation stage. The resolver does
its job during the existence of a particular piece of source code (checks
invariants, enhances the parse tree), and then gets disposed. That is, it
doesn't have to outlive the source code, contrary to the environment. It means
that it can be composed of the referential datatypes whose references live as
long as the resolved piece of the source code until it gets dropped.

```rust
pub struct Resolver<'a> {
    scopes: Vec<Scope<'a>>,
    // ...skipped...
}

pub struct Scope<'a> {
    vars: HashMap<&'a str, VarData<'a>>,
}

pub struct VarData<'a> {
    // ...skipped...
    token: &'a Token,  // token from the scanned source code
}
```

## Produced vs consumed

Let's get back to a "single-shot" interpreter concept for a while. You might
ask: why isn't `Value` a referential type, even when the environment is
`HashMap<&'a str, Value>`?

Here, I discovered another empirical pattern: if the algorithm produces data, it
must be of the owned datatype. If it only consumes data, the referential
datatype is enough.

What do I mean by "producing"? The interpreter illustrates this very well. Our
Lox language has string concatenation, using pretty common `+` operator. When
you concatenate 2 strings, a new one is allocated. If the interpreter value is
represented like this: `enum Value { Str(&'a str) /* ...skipped... */ }`, we
ought to have an intermediary data structure that owns the string that has been
newly created on the heap. Of course, there is no sense in such indirection: the
`Value`'s `Str` variant must own its `String` directly. The downside in this
case is that any string, including literals, must be cloned from the source to
the owned `Value` that will either live in the environment or will go further
down the interpretation flow.

In essence, if your algorithm builds your value from different pieces and
allocates it on the heap ("produces"), your data structure has to be composed
from owned datatypes.

Now, about the consuming side. If the algorithm needs to read or modify the data
without producing any new allocations, then it's enough to pass this piece of
data by reference.

<!-- prettier-ignore -->
> [!NOTE]
> Of course, the reference you pass to your consuming algorithm can be a reference
> to the instance of an owned datatype you've already defined to be produced. This
> highlights the following concept: Rust datatypes often have 2 forms,
> owned and borrowed. Recall `String` vs `str`, `Vec<T>` vs `[T]`,
> `PathBuf` vs `Path`, and so on. You can think about creating a borrowed form
> of your owned datatype if you find using it much on its own.

## Shared reference-friendly wrappers for referential data structures

It gets harder when we have to work with self-referential data structures,
infamous in Rust. Let's consider the following contrived example:

```rust
struct Counter<'a> {
    parent: Option<&'a mut Counter<'a>>, // note the same 'a twice
    n: u32,
}

fn main() {
    let mut root = Counter { parent: None, n: 0 };
    let mut child = Counter { parent: Some(&mut root), n: 0 };

    child.n += 1;
    root.n += 1;   // ERROR: cannot use `root.n` because it was mutably borrowed
    child.n += 1;  // the borrow must live until here
}
```

Because `Counter<'a>` sits behind `&mut`, it's invariant, so the compiler can't
shrink 'a to a short reborrow. The borrow of root must last as long as child's
type does, i.e. until child's last use. The parent is effectively frozen for the
child's whole life.

For contrast, change `&'a mut Counter<'a>` to `&'a Counter<'a>` and the lifetime
shrinks fine. Covariance is what makes shared references flexible, and its
absence is what makes this pattern unusable with `&mut`.

If you're an experienced Rustacean, you already know the answer: the `Counter`
struct should be rewritten as follows:

```rust
struct Counter {
    parent: Option<Rc<RefCell<Counter>>>,
    n: u32,
}
```

<!-- prettier-ignore -->
> [!NOTE]
> We're discussing plain Rust here and don't take into account modern crates like
> [safe_cell](https://crates.io/crates/self_cell) that were designed specifically
> to overcome this limitation but use some unsafe dark magic under the hood.

Our
[environment](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/environment.rs)
in its final implementation also falls for this because it needs to hold a
reference to the parent one. Also, you can notice another convenient approach
here: have a `Rc<RefCell<...>>`-wrapped internal data structure and holds the
data (`EnvData`):

```rust
pub struct Env {
    data: Rc<RefCell<EnvData>>,
}
```

This way, you can provide a clean public API for the wrapping struct and hide
all `borrow()` and `borrow_mut()` calls underneath. The only non-conventional
thing here is that even mutating methods of `Environment` accept shared `&self`.
The lengths you'll go to just keep the borrow checker happy…

<!-- markdownlint-disable MD013 -->

```rust
impl Env {
  // ...skipped...

  pub fn get(&self, name: &str) -> Option<Value> {
      self.data.borrow().get(name)
  }

  pub fn assign(&self, name: &Token, value: Value) -> Result<Value, RuntimeError> {
      self.data.borrow_mut().assign(name, value)
  }

  // ...skipped...
}
```

<!-- markdownlint-enable MD013 -->

Having a shared reference for a mutatable piece of data may also help when you
need to send your data through a deeply nested call stack, potentially, will
multiple mutable borrows within a single function. This is the exact case for
our `Visitor`s in the interpreter for
[expressions](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/expr_visitor.rs),
and
[statements](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/stmt_visitor.rs).

## Summary

In general, especially for an Rust beginner, it may be hard to approach data
structure design in Rust in a systematic way that doesn't look like some tribal
knowledge or black magic. But you can achieve a lot through practical experience
and non-biased thinking. And, your current mental framework is not a final
destination. Practice more, especially on problems with non-trivial algorithms
and deeply nested data structure. Explore the current state of Rust ecosystem in
regards to this topic, [lib.rs](https://lib.rs) is a great place for this. Watch
relevant content, stay up-to-date with Rust newsletters and other news channels.
And you'll be able to reason about this even beyond the official Rust patterns.
Or may even contribute to them.
