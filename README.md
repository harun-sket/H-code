# H-code

**H-code** is an experimental systems programming language created by **HYNAWEB**.

It is designed to feel clean like Python, compile through C like a low-level systems language, and eventually support powerful safety and performance features inspired by Rust, C++, Zig, and modern AI runtimes.

> Status: experimental prototype. Not production-ready yet.

---

## What H-code currently supports

H-code currently transpiles to C and compiles using `clang`.

Working prototype features:

- Python-style indentation
- `let` / `var` declarations
- `print(...)`
- Integer and floating-point arithmetic
- Comments using `//`
- Fixed arrays
- Dynamic integer lists
- `for` range loops
- `while` loops
- Functions with typed parameters
- Structs and struct fields
- Pointers with `&` and `*`
- Inline assembly strings
- Vector math prototypes
- Fast RAM / contiguous memory prototype for AI-style data

---

## Example

```hcode
func add(a: Int, b: Int) -> Int:
    return a + b

struct Player:
    health: Int
    score: Int
    level: Int

let sum = add(10, 20)
print(sum)

let hero = Player()
hero.health = 100
hero.score = 500
hero.level = 1

print(hero.health)
print(hero.score)
print(hero.level)
```

---

## Quick start on Termux

Install dependencies:

```bash
pkg update -y
pkg install python clang git -y
```

Compile and run an example:

```bash
python hcode_compiler.py examples/functions_structs.hcode
```

The compiler generates:

```text
output.c
hcode_app
```

Then it runs the native binary.

---

## AI / Vector prototype

H-code includes early vector operations:

```hcode
let cat = vector(0.2, 0.8, 0.1)
let dog = vector(0.3, 0.7, 0.2)

print(cat.similarity(dog))
print(cat.dot(dog))
print(cat.magnitude())
```

Current vector operations are prototype-level and currently use fixed 3D vectors.

---

## Fast RAM prototype

H-code can allocate a contiguous memory block for AI-style working memory:

```hcode
let ai_ram = ram(5)

ai_ram.store(0, 0.2, 0.8, 0.1)
ai_ram.store(1, 0.9, 0.1, 0.5)

print(ai_ram.load(0, 1))
print(ai_ram.load(1, 0))
```

This generates C memory access using stride-style indexing:

```c
ai_ram[(index * 3) + dimension]
```

This is similar to how tensor memory layouts work in lower-level AI systems.

---

## Inline assembly prototype

H-code supports raw assembly injection through C:

```hcode
asm "nop"
```

This transpiles to:

```c
__asm__ volatile ("nop");
```

Warning: inline assembly is unsafe and architecture-specific. Examples are intended for ARM64/Termux testing.

---

## Project structure

```text
H-code/
  hcode_compiler.py
  examples/
    arrays.hcode
    dynamic_lists.hcode
    loops_simple.hcode
    vectors.hcode
    fast_ram.hcode
    functions_structs.hcode
  README.md
  LICENSE
  .gitignore
```

---

## Roadmap

Planned improvements:

- Better type checker
- Full `if` / `else`
- Safer borrow/ownership rules
- Better string support
- Real module system
- Standard library
- File I/O
- Error handling
- More vector dimensions
- Matrix/tensor support
- Package manager
- Compiler CLI improvements
- Better diagnostics and error messages

---

## Safety note

H-code currently allows raw pointers, inline assembly, and manual memory patterns through its C backend. These features are powerful but unsafe. The Rust-like safety layer is still on the roadmap.

---

## License & Usage

Copyright (c) 2026 HYNAWEB.  
All rights reserved.

This is proprietary software. No permission is granted to use, copy, modify, distribute, sublicense, sell, or commercialize H-code without explicit written permission from HYNAWEB.

This is proprietary software. You are free to use the compiler and write your own .hcode files, but modifying or reverse-engineering the compiler is strictly prohibited. See `LICENSE` for full terms.
