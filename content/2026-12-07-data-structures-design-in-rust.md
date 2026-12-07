+++
title = "Data Structures Design in Rust"
date = 2026-12-07
description = "When should a Rust struct own its data, borrow it, or share it? Building a Lox interpreter helped me work through that choice."

[taxonomies]
tags = ["rust"]
categories = ["Rust"]

[extra]
og_image = "og/2026-12-07-data-structures-design-in-rust.png"
og_image_alt = "Preview of Data Structures Design in Rust"
+++

One of the first choices you run into in Rust is the (in)famous one between
`&str` and `String`. Both let you work with text. A `String` owns its contents,
while a string slice (`&str`) borrows them. Which one belongs in your struct?

Tutorials for beginners
[tend to suggest](https://corrode.dev/blog/flattening-rusts-learning-curve/#baby-steps)
using owned types like `String` and calling `.clone()` liberally. Even
experienced Rust developers recommend avoiding structs with lifetime parameters
where possible. I can see the appeal, but sometimes that leaves you copying a
string you only need to read. I wanted a way to tell when a lifetime parameter
was worth the trouble.

<!-- prettier-ignore -->
> [!NOTE]
> Throughout this article, I call structures that own their fields' data
> "owning data structures" (`struct S { field: String }`), and the ones that hold
> references "referring data structures" (`struct R<'a> { field: &'a str }`).

## Case study: an interpreter

Recently, I've been working on an
[interpreter](https://github.com/vittorius/lox-interpreter-rs) for the Lox
programming language, following Robert Nystrom's book
["Crafting Interpreters"](https://craftinginterpreters.com/) with the help of
[CodeCrafters](https://codecrafters.io/). An interpreter gives you plenty of
practice designing data structures. It scans the source for tokens, builds a
parse tree, and keeps track of variable bindings in an environment. The book's
first interpreter is written in Java. Translating it into Rust made me think
about who owns each token and how long it needs to stick around.

During this exercise, I found a mental model for choosing between owning and
referring data structures. It's helped me on a couple of projects since. I hope
it helps you, too.

## It starts with an algorithm

When I translate a design from a garbage-collected language into Rust, I have a
few questions about each value.

- Where is it allocated?
- What owns it?
- How long does it need to live?
- When does ownership change hands?

I find these questions easier to answer once I've walked through the algorithm.
Where does the value come from? Follow it to the last place it's used, and you
have a much better idea of what belongs in your struct.

## The lifetime of data

I didn't expect adding a read-eval-print loop (REPL) to change how I stored
variables. The challenge supplied its Lox programs as `.lox` files. Fair enough.
But hey, what's an interpreted language without a REPL where you can poke around
and break things? It turned out I had to rethink my
[environment](https://craftinginterpreters.com/statements-and-state.html#environments),
the data structure that holds the variable bindings for a session… :sweat:

When my interpreter runs a file, it keeps the source text in memory until
execution finishes. Even the top-level environment goes away before the source
does. That gives us a nice shortcut. The scanner can borrow each variable name
straight from the source, and the environment can use that same slice as a key.
We save a string allocation for each name.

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

Here, each binding name has type `&'a str`. The lifetime `'a` tells us how long
we can borrow from the `String` that holds the source. The same idea works for
token lexemes and string literals.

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
> Here's an example of the "lifetime virus". Once a literal borrows from the
> source, the token that contains it also needs a lifetime parameter. You can
> see how the annotations add up in a deeply nested parse tree. One alternative
> is to store spans that identify a range in the source by its offsets. The
> Rust compiler [does that](https://rustc-dev-guide.rust-lang.org/diagnostics.html#span),
> for example. But that's a story for another time.

In my REPL, definitions **outlive** the input that introduced them. Say I enter
`var name = "Lox";` and hit Enter. The interpreter drops that line once it's
processed it, but I still want to use `name` at the next prompt. I switched to
owned strings for token lexemes, string literals, and environment keys so the
interpreter could keep the names and values it needed.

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

I could still borrow in the
[resolver](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/resolver.rs).
Before execution, it walks the parse tree to work out which declaration a
variable refers to and check how it's used. The tokens are still around for that
whole pass, so each scope can borrow the variable names and keep a reference to
the token for each declaration.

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

Let's get back to the "single-shot" interpreter for a moment. If the environment
can borrow its keys, why does it own the `Value` in `HashMap<&'a str, Value>`?

Here's the next question I ask myself. Is the interpreter working with data that
already has an owner, or is it producing a value that needs one?

What do I mean by "producing"? Think about what happens when Lox evaluates
`"hel" + "lo"`. The result is `"hello"`, but neither operand contains that whole
string. If I represented it as
`enum Value<'a> { Str(&'a str) /* ...skipped... */ }`, something else would have
to own the concatenated string for as long as the value was in use.

I chose to let the `Str` variant own a `String` directly. That gives the result
of `+` a natural home. The trade-off in the single-shot interpreter is that even
a string literal gets copied when I turn it into an owned value.

Now think about a lookup. To find the binding for `name`, the environment only
needs to read the name for the duration of the call. A borrowed `&str` does the
job.

<!-- prettier-ignore -->
> [!NOTE]
> You can borrow from an owned value you already have. Think of familiar
> pairs like `String` and `str`, `Vec<T>` and `[T]`, or `PathBuf` and `Path`.
> If callers often need a view into part of your own data structure, it might
> be worth giving that view a type of its own.

## Shared reference-friendly wrappers for referential data structures

It gets trickier when one value needs a reference to another value of the same
type. Let's say we have a counter that borrows its parent.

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

The last line is what makes the middle one interesting. We use `child` again, so
its mutable borrow of `root` is still live when we try to write to `root.n`.
Even a write to that one field conflicts with the borrow of the whole counter.

There's another wrinkle in `&'a mut Counter<'a>`. The same lifetime appears
twice, and `&mut T` is invariant in `T`. That means Rust can't shorten the
lifetime inside `Counter<'a>` when reborrowing it mutably. A shared reference
would let us read the parent directly, but writing to `root.n` would still have
to wait until the borrow ends.

What if several parts of the interpreter need to keep a handle to the same
parent and update it at different times? Here's one way to represent that.

```rust
struct Counter {
    parent: Option<Rc<RefCell<Counter>>>,
    n: u32,
}
```

<!-- prettier-ignore -->
> [!NOTE]
> A child pointing to its parent is different from a struct that borrows from
> one of its own fields. For that second case, crates like
> [self_cell](https://crates.io/crates/self_cell) wrap the necessary unsafe
> code in a safe API.

I used `Rc<RefCell<…>>` for the interpreter's
[environment](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/environment.rs).
A child environment needs to keep its parent around and may need to update a
binding there. `Rc` lets several handles own the same environment, and `RefCell`
checks the borrows at runtime. I tucked both inside `Env`, a small wrapper
around the actual data, `EnvData`.

```rust
pub struct Env {
    data: Rc<RefCell<EnvData>>,
}
```

The wrapper keeps the `borrow()` and `borrow_mut()` calls inside the methods
that need them. Notice that even `assign`, which changes a binding, takes
`&self`. The lengths you'll go to just to keep the borrow checker happy…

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

This also comes in handy when I pass an environment down a deeply nested call
stack, as I do in the `Visitor` implementations for
[expressions](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/expr_visitor.rs)
and
[statements](https://github.com/vittorius/lox-interpreter-rs/blob/master/src/interpreter/stmt_visitor.rs).
A visitor can look up a binding and later assign to it through the same handle.
Each call finishes its borrow before the next one starts. Overlapping a mutable
borrow with another borrow of the same cell would still panic.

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
