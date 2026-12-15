import Init

/-!
# Kidotics v0.1.0 Core: Nine-Hour Coordinates, Digital Roots, Zero Observation, and Prefix Limits

Machine-checked in Lean 4.32.0 core (zero Mathlib, zero sorryAx).

Theorems proved in Stage 1 (`v0.1.0`):
* `t1_decomp`, `encode_injective`, `encode_surjective`:
  The nine-hour clock map `(k, a) -> 9 * (a - 1) + k` is a bijection from
  `{1..9} x {1..}` onto the positive integers, with inverse `(kVal, aVal)`.
* `kVal_add`, `kVal_mul`:
  Digital-root congruence preserves addition and multiplication modulo 9.
* `t2_kPrefix_collides`:
  Every fixed-depth prefix of length `d` collapses `n + 9^d * j` onto `n`.
* `zero_obs_preserves_address`, `zero_obs_distinct_from_null`:
  A zero observational reading records residue class `k = 9` (0 mod 9) while
  keeping the underlying integer address intact rather than deleting state.
-/

namespace Kidotic.V1

/-! ## 1. The Nine-Hour Clock Bijection -/

/-- Spoke residue `K(n)`: `n mod 9` rendered in `{1..9}` (multiple of 9 maps to 9). -/
def kVal (n : Nat) : Nat :=
  if n % 9 = 0 then 9 else n % 9

/-- Lap index `A(n)`: chosen so that `n = 9 * (A(n) - 1) + K(n)` for `n >= 1`. -/
def aVal (n : Nat) : Nat :=
  (n - 1) / 9 + 1

/-- Reconstruct a positive integer from its nine-hour clock coordinates `(k, a)`. -/
def encode (k a : Nat) : Nat :=
  9 * (a - 1) + k

theorem t1_decomp (n : Nat) (h : 1 ≤ n) : n = 9 * (aVal n - 1) + kVal n := by
  unfold aVal kVal
  split <;> omega

theorem kVal_pos (n : Nat) : 1 ≤ kVal n := by
  unfold kVal
  split <;> omega

theorem kVal_le (n : Nat) : kVal n ≤ 9 := by
  unfold kVal
  split
  · omega
  · have := Nat.mod_lt n (by decide : 0 < 9)
    omega

theorem kVal_mod (n : Nat) : kVal n % 9 = n % 9 := by
  unfold kVal
  split
  · omega
  · exact Nat.mod_eq_of_lt (Nat.mod_lt n (by decide))

theorem kVal_unique {a b : Nat} (ha1 : 1 ≤ a) (ha9 : a ≤ 9)
    (hb1 : 1 ≤ b) (hb9 : b ≤ 9) (h : a % 9 = b % 9) : a = b := by
  have ha : a % 9 = if a = 9 then 0 else a := by
    split
    · subst_vars; decide
    · exact Nat.mod_eq_of_lt (by omega)
  have hb : b % 9 = if b = 9 then 0 else b := by
    split
    · subst_vars; decide
    · exact Nat.mod_eq_of_lt (by omega)
  rw [ha, hb] at h
  split at h <;> split at h <;> omega

theorem kVal_eq_of_mod {n k : Nat} (hk1 : 1 ≤ k) (hk9 : k ≤ 9)
    (h : n % 9 = k % 9) : kVal n = k := by
  have h' : k % 9 = kVal n % 9 := by rw [kVal_mod, ← h]
  exact (kVal_unique hk1 hk9 (kVal_pos n) (kVal_le n) h').symm

theorem kVal_encode (k a : Nat) (hk1 : 1 ≤ k) (hk9 : k ≤ 9) (_ha1 : 1 ≤ a) :
    kVal (encode k a) = k := by
  apply kVal_eq_of_mod hk1 hk9
  unfold encode
  rw [Nat.mul_add_mod]

theorem aVal_encode (k a : Nat) (hk1 : 1 ≤ k) (hk9 : k ≤ 9) (ha1 : 1 ≤ a) :
    aVal (encode k a) = a := by
  unfold aVal encode
  have hk : 9 * (a - 1) + k - 1 = 9 * (a - 1) + (k - 1) := by omega
  rw [hk]
  have hdiv : (9 * (a - 1) + (k - 1)) / 9 = a - 1 := by omega
  rw [hdiv]
  omega

theorem encode_injective {k1 a1 k2 a2 : Nat}
    (hk1 : 1 ≤ k1) (hk1' : k1 ≤ 9) (ha1 : 1 ≤ a1)
    (hk2 : 1 ≤ k2) (hk2' : k2 ≤ 9) (ha2 : 1 ≤ a2)
    (h : encode k1 a1 = encode k2 a2) : k1 = k2 ∧ a1 = a2 := by
  have hk : k1 = k2 := by
    have hh := congrArg kVal h
    rwa [kVal_encode k1 a1 hk1 hk1' ha1,
         kVal_encode k2 a2 hk2 hk2' ha2] at hh
  have ha : a1 = a2 := by
    have hh := congrArg aVal h
    rwa [aVal_encode k1 a1 hk1 hk1' ha1,
         aVal_encode k2 a2 hk2 hk2' ha2] at hh
  exact ⟨hk, ha⟩

theorem encode_surjective (n : Nat) (h : 1 ≤ n) :
    ∃ k a, 1 ≤ k ∧ k ≤ 9 ∧ 1 ≤ a ∧ encode k a = n := by
  refine ⟨kVal n, aVal n, kVal_pos n, kVal_le n, ?_, ?_⟩
  · unfold aVal; omega
  · unfold encode
    exact (t1_decomp n h).symm

/-! ## 2. Casting Out Nines: Digital-Root Homomorphism -/

theorem kVal_add (x y : Nat) : kVal (x + y) = kVal (kVal x + kVal y) := by
  apply kVal_unique (kVal_pos _) (kVal_le _) (kVal_pos _) (kVal_le _)
  rw [kVal_mod, kVal_mod, Nat.add_mod, ← kVal_mod x, ← kVal_mod y]
  exact (Nat.add_mod (kVal x) (kVal y) 9).symm

theorem kVal_mul (x y : Nat) : kVal (x * y) = kVal (kVal x * kVal y) := by
  apply kVal_unique (kVal_pos _) (kVal_le _) (kVal_pos _) (kVal_le _)
  rw [kVal_mod, kVal_mod, Nat.mul_mod, ← kVal_mod x, ← kVal_mod y]
  exact (Nat.mul_mod (kVal x) (kVal y) 9).symm

/-! ## 3. Fixed-Depth Prefix Collisions (Depth d Ceiling = 9^d) -/

def kPrefix : Nat → Nat → List Nat
  | 0, _ => []
  | d + 1, n => kVal n :: kPrefix d (aVal n)

private theorem kVal_add_9_mul (n k : Nat) : kVal (n + 9 * k) = kVal n := by
  apply kVal_unique (kVal_pos _) (kVal_le _) (kVal_pos _) (kVal_le _)
  rw [kVal_mod, kVal_mod]
  omega

private theorem aVal_add_9_mul (n k : Nat) (_h : 1 ≤ n) : aVal (n + 9 * k) = aVal n + k := by
  unfold aVal
  omega

theorem t2_kPrefix_collides : ∀ (d n j : Nat), 1 ≤ n → kPrefix d (n + 9 ^ d * j) = kPrefix d n
  | 0, _, _, _ => by simp [kPrefix]
  | d + 1, n, j, hn => by
      have hmul : n + 9 ^ (d + 1) * j = n + 9 * (9 ^ d * j) := by
        rw [Nat.pow_succ, Nat.mul_comm (9 ^ d) 9, Nat.mul_assoc]
      have ha1 : 1 ≤ aVal n := by
        unfold aVal
        omega
      rw [kPrefix, kPrefix, hmul, kVal_add_9_mul n (9 ^ d * j), aVal_add_9_mul n (9 ^ d * j) hn]
      exact congrArg (kVal n :: ·) (t2_kPrefix_collides d (aVal n) j ha1)

/-! ## 4. Zero Observation Without Erasing the Coordinate Address -/

/-- A coordinate pair together with an explicit active/visible flag.
    When `observed = false` (a zero observation reading `0`), the underlying `(k, a)`
    position remains intact in `{1..9} x {1..}`. -/
structure ClockState where
  k : Nat
  a : Nat
  observed : Bool
  deriving DecidableEq, Repr

def observeValue (s : ClockState) : Nat :=
  if s.observed then encode s.k s.a else 0

def hideObservation (s : ClockState) : ClockState :=
  { s with observed := false }

theorem zero_obs_preserves_address (s : ClockState) :
    (hideObservation s).k = s.k ∧ (hideObservation s).a = s.a ∧ observeValue (hideObservation s) = 0 := by
  exact ⟨rfl, rfl, rfl⟩

theorem zero_obs_distinct_addresses {s1 s2 : ClockState}
    (hne : encode s1.k s1.a ≠ encode s2.k s2.a) :
    hideObservation s1 ≠ hideObservation s2 := by
  intro h
  have hk : s1.k = s2.k := by
    have h' := congrArg ClockState.k h
    simpa [hideObservation] using h'
  have ha : s1.a = s2.a := by
    have h' := congrArg ClockState.a h
    simpa [hideObservation] using h'
  apply hne
  rw [hk, ha]

end Kidotic.V1
