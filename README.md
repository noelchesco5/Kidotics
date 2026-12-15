<div align="center">

<img src="assets/klogo.svg" alt="Kidotics logo" width="128" height="128" />

# Kidotics (`v0.1.0`)

**On Counting Without a Dead Zero: Nine-Hour Modular Coordinates, Zero Observation, and Fixed-Depth Prefix Limits**

*A pure-arithmetic proposition and preprint asking an evening question about why we count from one to ten, traced from ancient tallying and zero to a machine-checked arithmetic core in Lean 4.*

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25249730-1D4ED8.svg)](https://doi.org/10.5281/zenodo.25249730)
[![lean](https://img.shields.io/badge/lean%204.32.0-8%20theorems%20%7C%200%20sorryAx-0F172A.svg)](lean/KidoticCore.lean)
[![python](https://img.shields.io/badge/self--checks-6%2F6%20passing-059669.svg)](src/kidotics.py)
[![license](https://img.shields.io/badge/paper-CC--BY--4.0%20%7C%20code-Apache--2.0-334155.svg)](LICENSE)

[Full Preprint PDF](zenodo_upload/Kidotics-v0.1.0-Preprint.pdf) | [Zenodo Record (`10.5281/zenodo.25249730`)](https://doi.org/10.5281/zenodo.25249730) | [Interactive Proof Folio](https://noelchesco5.github.io/Kidotics/) | [Lean 4 Formal Companion](lean/KidoticCore.lean)

</div>

---

## Have You Ever Wondered Why We Count From One to Ten?

Start with the simplest thing in arithmetic. Hold up your hands and count: `1, 2, 3, 4, 5, 6, 7, 8, 9`, and then right when `10` arrives, something subtle happens. Instead of inventing a tenth symbol, we write a `1` beside a `0` and walk back to the start of the list.

Look closely at that `0`. In school we are told zero means "nothing", an empty chair, zero apples on a table. Yet on the page, `10` is not empty at all. Zero acts as a quiet witness telling you that one full lap has just closed, even while the visible digit looks like absence. Hold that **zero observation** for a moment.

Ten years ago, on a quiet evening just like this one, I asked myself a similar question: *what if counting never needed zero as an absence inside the cycle at all, and what does the choice between resetting at nine vs ten actually cost when we try to summarize big numbers with small ones?*

---

## A Short Detour Into History

Humans did not arrive at ten because mathematics forced ten upon the universe. We arrived at ten mostly because we happen to carry ten fingers:

- **Before zero had a name:** Early tally sticks and Roman numerals counted forward symbol by symbol without a zero digit (`I, II, ..., IX, X`). Ancient Mesopotamian scribes eventually left an empty wedge space inside positional columns to keep `61` distinct from `3601`, yet still treated that gap as missing ink rather than a mathematical object.
- **Brahmagupta (628 CE):** In *Brahmasphutasiddhanta*, Brahmagupta wrote down explicit arithmetic rules for zero (`sunya`) as a real quantity rather than merely a blank column: numbers could vanish under subtraction, balance positives and negatives, and keep structure even when an observation read zero.
- **Al-Khwarizmi and Fibonacci's *Liber Abaci* (1202):** When Hindu-Arabic positional numerals spread across the Mediterranean, merchants and calculators needed a fast sanity check for huge hand computations. That check became **casting out nines**: add the digits of a number until a single value `1..9` remains, and check that sums and products still agree modulo `9`. Notice how casting out nines already quietly flips `0 mod 9` into `9` so every non-zero result keeps a visible residue in `{1..9}`.

Looking at that history gives us two sharp lessons right from first principles:
1. **Counting in tens leaves a quiet gap:** `10` resets on the tenth step, whereas arithmetic modulo `9` (`1..9`) divides integers cleanly into laps of length `9` with no dead zero residue inside the spoke list.
2. **A zero observation is not erased structure:** If a readout reports `0` because an observation channel is muted or hidden, the underlying coordinate `(K, A)` does not vanish into non-existence.

---

## First Principles: The Nine-Hour Clock

Instead of thinking in endless flat lines (`1, 2, 3, ...`), wrap every positive integer around a dial with exactly nine hours: `K = 1, 2, 3, 4, 5, 6, 7, 8, 9`. Each time you pass `9`, the hour hand returns to `1` and you increment a lap counter `A = 1, 2, 3, ...`.

Every positive integer `N >= 1` lands at a unique coordinate pair `(K, A)`:

```text
N = 9 * (A - 1) + K ,   where K in {1..9} and A >= 1
```

Reversing it takes two integer operations:

```text
K(N) = 9            if N mod 9 == 0, else N mod 9
A(N) = (N - 1) // 9 + 1
```

Look at what happens at the classic base-10 boundary `9 -> 10`:
- `9` sits at the apex `(K = 9, A = 1)`: `9 * (1 - 1) + 9 = 9`.
- `10` steps cleanly onto `(K = 1, A = 2)`: `9 * (2 - 1) + 1 = 10`.
- `18` sits one lap directly above `9` at `(K = 9, A = 2)`: `9 * (2 - 1) + 9 = 18`.

<div align="center">
<img src="charts/nine_hour_clock_spiral.svg" alt="Nine-Hour Clock Polar Map for N = 1..36" width="720" />
</div>

Because `(K, A) -> 9(A - 1) + K` has a clean two-sided inverse, **not a single positive integer is skipped or duplicated** (`encode_injective` and `encode_surjective` in [KidoticCore.lean](lean/KidoticCore.lean)).

| Integer `N` | Spoke `K` | Lap `A` | Recursive `1..9` Digits | Check `9(A - 1) + K` |
|---:|---:|---:|---|---:|
| `1` | `1` | `1` | `[1]` | `9(0) + 1 = 1` |
| `9` | `9` | `1` | `[9]` | `9(0) + 9 = 9` |
| `10` | `1` | `2` | `[1, 2]` | `9(1) + 1 = 10` |
| `18` | `9` | `2` | `[9, 2]` | `9(1) + 9 = 18` |
| `82` | `1` | `10` | `[1, 1, 2]` | `9(9) + 1 = 82` |
| `2026` | `1` | `226` | `[1, 1, 8, 3]` | `9(225) + 1 = 2026` |

---

## Casting Out Nines: Why `K` Conserves Sums and Products

Once numbers sit on the nine-hour dial, spoke arithmetic behaves cleanly even for huge integers. Reducing modulo `9` (while rendering `0 mod 9` as `9`) gives a genuine homomorphism on positive integers:

```text
K(x + y) = K(K(x) + K(y))
K(x * y) = K(K(x) * K(y))
```

In plain words: **you can take the shadow first and combine shadows, or combine big numbers first and take the shadow at the end. Both routes land on the exact same spoke `K`.** Notice also how `K = 9` acts as the absorbing zero of the table (`9 * anything -> 9`), while `{3, 6}` fold into `9` whenever multiplied by `3` or `6`.

<div align="center">
<img src="charts/digital_root_table.svg" alt="Multiplication Cayley Table Modulo 9" width="660" />
</div>

---

## Zero Observation Without Erasure

Return to the question we started with: *if an observer reads zero, was the underlying state destroyed?*

Formalize a clock address as a record `ClockState = (k, a, observed)` where `observeValue(s)` returns `9(a - 1) + k` when `observed = true` and `0` when `observed = false`. Calling `hideObservation` sets the readout to `0`, yet:

1. `hideObservation(s)` keeps both `k` and `a` completely unchanged (`zero_obs_preserves_address`).
2. Two distinct integers such as `9` (`k = 9, a = 1`) and `18` (`k = 9, a = 2`) both read `0` when muted, yet remain strictly distinguishable at the coordinate level (`zero_obs_distinct_addresses`).

That separates **measurement collapse** (`readout = 0`) from **structural erasure**.

---

## Fixed-Depth Prefix Limits (`9^d` Pigeonhole Ceiling)

If `K` watches arithmetic cleanly with just one digit in `{1..9}`, can a fixed short summary watch arbitrarily huge numbers without losing information?

Define the length-`d` Kidotic prefix `kPrefix(d, N)` by taking `K(N)` and stepping up `d - 1` times into `A(N)`. It is tempting to hope a short `d`-digit prefix separates numbers uniquely. In fact, an exact counting wall blocks it:

```text
For every depth d >= 0, every N >= 1, and every lap jump j >= 0:
    kPrefix(d, N + 9^d * j) = kPrefix(d, N)
```

Because there are only `9^d` possible strings of length `d` drawn from `{1..9}`, by the pigeonhole principle any subset of `9^d + 1` integers forces at least one exact collision:

- At depth `d = 1`: `1` and `10 = 1 + 9^1` share prefix `[1]`.
- At depth `d = 2`: `1` and `82 = 1 + 9^2` share prefix `[1, 1]`.
- At depth `d = 3`: `1` and `730 = 1 + 9^3` share prefix `[1, 1, 1]`.

To recover `N` without loss, you must retain either the full recursive stream (`encode_digits` until `A` reaches `1..9`) or keep the lap remainder `(K, A)` intact.

<div align="center">
<img src="charts/prefix_pigeonhole_ceiling.svg" alt="Fixed-Depth Prefix Pigeonhole Ceiling" width="720" />
</div>

---

## Machine-Checked Verification Ledger (`v0.1.0`)

Every core theorem in Stage 1 is proved independently in **Lean 4.32.0 core** ([lean/KidoticCore.lean](lean/KidoticCore.lean)) with zero Mathlib dependencies and zero `sorryAx`, paired with deterministic computational verification in [src/kidotics.py](src/kidotics.py).

| Claim | Formal Lean 4 Symbol | Axioms Reported (`verify.lean`) | Computational Verification |
|---|---|---|---|
| Nine-hour clock decomposition | `Kidotic.V1.t1_decomp` | `[propext, Quot.sound]` | `1..20,000` (`0` failures) |
| Clock injectivity | `Kidotic.V1.encode_injective` | `[propext, Quot.sound]` | `1..20,000` (`0` failures) |
| Clock surjectivity | `Kidotic.V1.encode_surjective` | `[propext, Quot.sound]` | `1..20,000` (`0` failures) |
| Additive digital root conservation | `Kidotic.V1.kVal_add` | `[propext, Quot.sound]` | `62,500` pairs (`1..250 x 1..250`) |
| Multiplicative digital root conservation | `Kidotic.V1.kVal_mul` | `[propext, Quot.sound]` | `62,500` pairs (`1..250 x 1..250`) |
| Exact fixed-depth prefix collision law | `Kidotic.V1.t2_kPrefix_collides` | `[propext, Quot.sound]` | `d in {1, 2, 3}`, `N <= 1,000` |
| Zero observation preserves coordinates | `Kidotic.V1.zero_obs_preserves_address` | `none` (pure kernel) | [src/kidotics.py](src/kidotics.py) |
| Distinct muted addresses stay distinct | `Kidotic.V1.zero_obs_distinct_addresses` | `none` (pure kernel) | [src/kidotics.py](src/kidotics.py) |

---

## Reproduce Everything Locally

```powershell
# 1. Run all pure-Python Stage 1 checks and regenerate charts/*.svg
python src/kidotics.py --charts

# 2. Machine-check all 8 Lean 4 theorems and audit axioms (0 sorryAx)
powershell -ExecutionPolicy Bypass -File lean/check.ps1
```

## Repository Structure

```text
Kidotics/
|-- assets/                  # klogo SVG/PNG marks and social card
|-- charts/                  # Deterministic SVG charts (spiral, table, pigeonhole)
|-- docs/                    # GitHub Pages interactive proof folio
|-- lean/                    # Lean 4.32.0 formal companion + axiom audit
|-- src/                     # Pure-Python verification script + chart checks
|-- zenodo_upload/           # Zenodo v0.1.0 preprint PDF, metadata, CFF, README
`-- LICENSE                  # Apache-2.0
```
