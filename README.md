# H-code (v1.3.0) 🚀

**A fast systems programming language with Python-like syntax, C backend, parallel compute, and the DTSFS networking protocol.**

Built by [HYNAWEB](https://github.com/harun-sket).

---

## ⚡ Why H-code?

H-code transpiles to optimized C and compiles via Clang/GCC. It gives you the readability of Python with the raw, bare-metal performance of C. 

**No garbage collector. No runtime overhead. Just native machine code.**

## 🌟 New in v1.3.0

### 🌐 DTSFS Protocol (Secure, Fast, Small)
A custom binary-first networking protocol built entirely in H-code.
- **Raw TCP Sockets:** `net.listen()`, `net.connect()`, `net.send()`, `net.recv()`
- **Ultra-lightweight:** 9-byte packet overhead (vs 50+ in JSON).
- **Zero-trust architecture** ready for edge computing and AI vector transfer.

### 🧠 Parallel Compute
Built-in POSIX threading for multi-core execution.
- **8-thread parallel kernels** verified bit-exact against sequential references.
- **Benchmark:** 1.107 Billion Multiply-Accumulates per second on a $150 phone.

### 🧮 Math & Float Support
- Full `Float[]` array support for linear algebra.
- Standard library `linalg` module (`dot`, `mean`, `max`, `mag2`).

### 🧵 String Primitives & Logic
- `str.len()`, `str.char_at()`, `str.concat()`, `str.from_char()`
- Boolean logic: `and`, `or`, `not`

---

## 📊 Benchmarks (POCO C55 / Helio G85 / 8 Cores)

| Configuration | 20M Elements | Throughput | Speedup |
|---|---|---|---|
| `-O0` Sequential | 149.02 ms | 134 M MAC/s | 1.00x |
| `-O0` Parallel ×8 | 57.10 ms | 350 M MAC/s | 2.61x |
| **`-O2` Sequential** | **20.38 ms** | **981 M MAC/s** | **7.31x** |
| **`-O2` Parallel ×8** | **18.06 ms** | **1.107 G MAC/s** | **8.24x** |

*Compiler auto-vectorization (NEON SIMD) combined with 8-thread parallelization saturates the LPDDR4X memory bus at 8.86 GB/s.*

---

## 🛠️ Installation

```bash
npm install -g hcode-lang
```

## 💻 Usage

```bash
# Compile and run
hcode run my_script.hcode

# Or use npx
npx hcode-lang run my_script.hcode
```

### Example: Parallel Dot Product
```hcode
import linalg

let a = [1, 2, 3, 4]
let b = [5, 6, 7, 8]

print("Dot product:")
print(dot(a, b, 4))
```

---

## 🛡️ License

**HYNAWEB Usage License**
H-code is free to use for building applications. You own your `.hcode` files. 
Modifying, reverse-engineering, or redistributing the compiler source code is strictly prohibited. See `LICENSE` for full terms.

---

*Built on a $150 phone. Shipped to the world.* ☠️🔥
