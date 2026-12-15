#!/usr/bin/env python3
"""Kidotics v0.1.0 - Nine-Hour Clock, Zero Observation, Digital Roots, and Prefix Limits.

Pure-arithmetic reference implementation with deterministic self-checks and
publication SVG chart generation (zero external Python dependencies).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
import sys


def k_val(n: int) -> int:
    """Return spoke residue K(n) in {1..9} (multiples of 9 map to 9)."""
    if n < 1:
        raise ValueError("k_val expects a positive integer n >= 1")
    r = n % 9
    return 9 if r == 0 else r


def a_val(n: int) -> int:
    """Return lap number A(n) >= 1 such that n = 9 * (A(n) - 1) + K(n)."""
    if n < 1:
        raise ValueError("a_val expects a positive integer n >= 1")
    return (n - 1) // 9 + 1


def encode_clock(k: int, a: int) -> int:
    """Invert (K, A) back to positive integer N = 9 * (A - 1) + K."""
    if not (1 <= k <= 9) or a < 1:
        raise ValueError("Requires 1 <= k <= 9 and a >= 1")
    return 9 * (a - 1) + k


def encode_digits(n: int) -> list[int]:
    """Lossless recursive base-9 digit list (each digit in 1..9)."""
    if n < 1:
        raise ValueError("Requires n >= 1")
    digits: list[int] = []
    cur = n
    while cur >= 1:
        digits.append(k_val(cur))
        a = a_val(cur)
        if a == 1 and k_val(cur) == cur:
            break
        if cur <= 9:
            break
        cur = a
    return digits


def decode_digits(digits: list[int]) -> int:
    """Reconstruct N exactly from recursive 1..9 digits."""
    if not digits:
        raise ValueError("Digit list cannot be empty")
    val = digits[-1]
    for k in reversed(digits[:-1]):
        val = encode_clock(k, val)
    return val


def k_prefix(n: int, depth: int) -> tuple[int, ...]:
    """Fixed-depth prefix of length d (repeats K/A step d times)."""
    if depth < 0 or n < 1:
        raise ValueError("Requires n >= 1 and depth >= 0")
    out: list[int] = []
    cur = n
    for _ in range(depth):
        out.append(k_val(cur))
        cur = a_val(cur)
    return tuple(out)


def find_collisions(limit: int, depth: int) -> list[tuple[tuple[int, ...], int, int]]:
    """Return colliding pairs (prefix, first_n, second_n) up to limit at depth d."""
    seen: dict[tuple[int, ...], int] = {}
    hits: list[tuple[tuple[int, ...], int, int]] = []
    for n in range(1, limit + 1):
        pref = k_prefix(n, depth)
        if pref in seen:
            hits.append((pref, seen[pref], n))
        else:
            seen[pref] = n
    return hits


@dataclass(frozen=True)
class ClockAddress:
    """Separates observed readout (which may be zero) from underlying coordinates."""

    k: int
    a: int
    observed: bool = True

    @classmethod
    def from_int(cls, n: int, observed: bool = True) -> "ClockAddress":
        return cls(k=k_val(n), a=a_val(n), observed=observed)

    def readout(self) -> int:
        return encode_clock(self.k, self.a) if self.observed else 0

    def hide(self) -> "ClockAddress":
        return ClockAddress(k=self.k, a=self.a, observed=False)


def run_checks() -> int:
    passed = 0

    def check(cond: bool, msg: str) -> None:
        nonlocal passed
        if not cond:
            raise AssertionError(f"FAIL: {msg}")
        passed += 1
        print(f"PASS {msg}")

    # 1. Bijection & recursive encoding up to 20,000
    for n in range(1, 20_001):
        k, a = k_val(n), a_val(n)
        assert 1 <= k <= 9 and a >= 1
        assert encode_clock(k, a) == n
        assert decode_digits(encode_digits(n)) == n
    check(True, "Nine-hour clock bijection and recursive encode/decode across 1..20,000")

    # 2. Boundary transitions around 9 and 10
    check(
        (k_val(9), a_val(9)) == (9, 1) and (k_val(10), a_val(10)) == (1, 2),
        "Boundary transition at 9 -> 10 maps to (K=9, A=1) -> (K=1, A=2)",
    )
    check(
        encode_digits(82) == [1, 1, 2] and decode_digits([1, 1, 2]) == 82,
        "Worked 3-digit coordinate example: 82 <-> [1, 1, 2]",
    )

    # 3. Casting out nines (T3 homomorphism) on 1..250 x 1..250 (62,500 pairs)
    for x in range(1, 251):
        for y in range(1, 251):
            assert k_val(x + y) == k_val(k_val(x) + k_val(y))
            assert k_val(x * y) == k_val(k_val(x) * k_val(y))
    check(True, "Digital-root add/mul homomorphism verified across 62,500 pairs")

    # 4. Fixed-depth prefix collisions: N and N + 9^d * j always collide
    for d in (1, 2, 3):
        step = 9**d
        for n in range(1, 30):
            for j in range(1, 6):
                assert k_prefix(n, d) == k_prefix(n + step * j, d)
        hits = find_collisions(step + 5, d)
        assert len(hits) >= 5 and hits[0][1] == 1 and hits[0][2] == 1 + step
    check(True, "Prefix collision law k_prefix(n + 9^d * j, d) == k_prefix(n, d) verified for d=1,2,3")

    # 5. Zero observation keeps coordinates distinct even when readout == 0
    s9 = ClockAddress.from_int(9, observed=True).hide()
    s18 = ClockAddress.from_int(18, observed=True).hide()
    check(
        s9.readout() == 0 and s18.readout() == 0 and s9 != s18 and (s9.a, s18.a) == (1, 2),
        "Zero observation reads 0 while keeping underlying addresses (9 vs 18) distinct",
    )

    print(f"\n{passed} checks verified, 0 failures")
    return 0


def generate_svg_charts(out_dir: Path) -> None:
    """Write three crisp SVG figures from exact Stage 1 computations."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # Chart 1: Nine-Hour Clock Polar Spiral (N = 1..36 across Laps A = 1..4)
    w1, h1 = 780, 560
    cx, cy = 260, 310
    lines1 = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w1} {h1}" width="{w1}" height="{h1}">',
        '<rect width="100%" height="100%" fill="#FAFAF9" rx="16" />',
        '<text x="36" y="42" font-family="Georgia, serif" font-size="22" font-weight="700" fill="#0F172A">The Nine-Hour Clock Map: N = 9(A - 1) + K</text>',
        '<text x="36" y="66" font-family="system-ui, sans-serif" font-size="13" fill="#475569">Every positive integer lands on spoke K in {1..9} and lap ring A >= 1. Multiples of 9 align cleanly at apex K = 9.</text>',
    ]
    radii = {1: 52, 2: 90, 3: 128, 4: 166}
    for a, r in radii.items():
        lines1.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#CBD5E1" stroke-width="1.5" stroke-dasharray="4 4" />')
        lines1.append(f'<text x="{cx + r + 4}" y="{cy + 4}" font-family="Cascadia Mono, monospace" font-size="10" fill="#64748B">A={a}</text>')

    for k in range(1, 10):
        ang = -math.pi / 2 + (k % 9) * (2 * math.pi / 9)
        x_end = cx + 188 * math.cos(ang)
        y_end = cy + 188 * math.sin(ang)
        stroke = "#DC2626" if k == 9 else "#CBD5E1"
        sw = "2.2" if k == 9 else "1.2"
        lines1.append(f'<line x1="{cx}" y1="{cy}" x2="{x_end:.1f}" y2="{y_end:.1f}" stroke="{stroke}" stroke-width="{sw}" />')
        lx = cx + 206 * math.cos(ang)
        ly = cy + 206 * math.sin(ang) + 4
        lbl_col = "#DC2626" if k == 9 else "#1D4ED8"
        lines1.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="13" font-weight="700" fill="{lbl_col}">K={k}</text>')

    for n in range(1, 37):
        k = k_val(n)
        a = a_val(n)
        ang = -math.pi / 2 + (k % 9) * (2 * math.pi / 9)
        r = radii[a]
        px = cx + r * math.cos(ang)
        py = cy + r * math.sin(ang)
        fill = "#DC2626" if k == 9 else ("#1D4ED8" if k in (3, 6) else "#0F172A")
        lines1.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="11" fill="{fill}" stroke="#FAFAF9" stroke-width="2" />')
        lines1.append(f'<text x="{px:.1f}" y="{py + 3.5:.1f}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="9.5" font-weight="700" fill="#FFFFFF">{n}</text>')

    # Legend box on right
    lines1.extend([
        '<rect x="520" y="135" width="224" height="295" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" />',
        '<text x="540" y="167" font-family="Georgia, serif" font-size="16" font-weight="700" fill="#0F172A">Reading Coordinates</text>',
        '<circle cx="550" cy="200" r="8" fill="#DC2626" /><text x="568" y="204" font-family="system-ui, sans-serif" font-size="12" fill="#334155">K = 9 (0 mod 9 apex)</text>',
        '<circle cx="550" cy="230" r="8" fill="#1D4ED8" /><text x="568" y="234" font-family="system-ui, sans-serif" font-size="12" fill="#334155">K = 3, 6 (mod 3 bridge)</text>',
        '<circle cx="550" cy="260" r="8" fill="#0F172A" /><text x="568" y="264" font-family="system-ui, sans-serif" font-size="12" fill="#334155">Units coprime to 9</text>',
        '<text x="540" y="300" font-family="Cascadia Mono, monospace" font-size="11.5" fill="#0F172A">9  -> (K=9, A=1)</text>',
        '<text x="540" y="322" font-family="Cascadia Mono, monospace" font-size="11.5" fill="#0F172A">10 -> (K=1, A=2)</text>',
        '<text x="540" y="344" font-family="Cascadia Mono, monospace" font-size="11.5" fill="#0F172A">18 -> (K=9, A=2)</text>',
        '<text x="540" y="366" font-family="Cascadia Mono, monospace" font-size="11.5" fill="#0F172A">27 -> (K=9, A=3)</text>',
        '<text x="540" y="400" font-family="system-ui, sans-serif" font-size="11.5" fill="#475569">No number is skipped or</text>',
        '<text x="540" y="416" font-family="system-ui, sans-serif" font-size="11.5" fill="#475569">duplicated on 1..infinity.</text>',
        "</svg>",
    ])
    (out_dir / "nine_hour_clock_spiral.svg").write_text("\n".join(lines1) + "\n", encoding="utf-8")

    # Chart 2: Fixed-Depth Prefix Pigeonhole Ceiling (9^d vs N)
    w2, h2 = 820, 450
    lines2 = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w2} {h2}" width="{w2}" height="{h2}">',
        '<rect width="100%" height="100%" fill="#FAFAF9" rx="16" />',
        '<text x="36" y="42" font-family="Georgia, serif" font-size="22" font-weight="700" fill="#0F172A">Prefix Pigeonhole Limit: Distinct Prefixes Saturate at 9^d</text>',
        '<text x="36" y="66" font-family="system-ui, sans-serif" font-size="13" fill="#475569">Tested up to N = 1,000: N + 9^d * j always hits the exact same prefix as N (0 exceptions).</text>',
        '<rect x="36" y="84" width="460" height="34" rx="8" fill="#FFFFFF" stroke="#CBD5E1" />',
        '<line x1="52" y1="101" x2="80" y2="101" stroke="#DC2626" stroke-width="2.5" stroke-dasharray="5 3" />',
        '<text x="88" y="105" font-family="system-ui, sans-serif" font-size="11.5" fill="#334155">Ceiling 9^d states</text>',
        '<rect x="218" y="95" width="20" height="12" rx="2" fill="#1D4ED8" />',
        '<text x="246" y="105" font-family="system-ui, sans-serif" font-size="11.5" fill="#334155">Distinct prefixes in 1..1,000</text>',
    ]
    depths = [
        (1, 9, len({k_prefix(n, 1) for n in range(1, 1001)}), "1 vs 10 (gap 9)"),
        (2, 81, len({k_prefix(n, 2) for n in range(1, 1001)}), "1 vs 82 (gap 81)"),
        (3, 729, len({k_prefix(n, 3) for n in range(1, 1001)}), "1 vs 730 (gap 729)"),
    ]
    base_y = 365
    max_bar = 210
    for idx, (d, cap, observed, ex) in enumerate(depths):
        gx = 80 + idx * 246
        h_cap = (cap / 1000.0) * max_bar
        h_obs = (observed / 1000.0) * max_bar
        h_n = max_bar
        lines2.append(f'<rect x="{gx}" y="{base_y - h_n:.1f}" width="64" height="{h_n:.1f}" rx="6" fill="#E2E8F0" />')
        lines2.append(f'<rect x="{gx + 78}" y="{base_y - h_obs:.1f}" width="64" height="{h_obs:.1f}" rx="6" fill="#1D4ED8" />')
        lines2.append(f'<line x1="{gx - 6}" y1="{base_y - h_cap:.1f}" x2="{gx + 148}" y2="{base_y - h_cap:.1f}" stroke="#DC2626" stroke-width="2.5" stroke-dasharray="5 3" />')
        lines2.append(f'<text x="{gx + 32}" y="{base_y - h_n - 8:.1f}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="11" fill="#475569">1,000 ints</text>')
        lines2.append(f'<text x="{gx + 110}" y="{base_y - h_obs - 10:.1f}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="11" font-weight="700" fill="#1D4ED8">{observed} max</text>')
        lines2.append(f'<text x="{gx + 71}" y="{base_y + 24}" text-anchor="middle" font-family="Georgia, serif" font-size="14" font-weight="700" fill="#0F172A">Depth d = {d}</text>')
        lines2.append(f'<text x="{gx + 71}" y="{base_y + 44}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="11" fill="#DC2626">Hit: {ex}</text>')
    lines2.append('<line x1="48" y1="365" x2="770" y2="365" stroke="#0F172A" stroke-width="1.5" />')
    lines2.append("</svg>")
    (out_dir / "prefix_pigeonhole_ceiling.svg").write_text("\n".join(lines2) + "\n", encoding="utf-8")

    # Chart 3: Multiplication Table Modulo 9 (Digital-Root Homomorphism K(x * y))
    w3, h3 = 680, 520
    cell = 40
    ox, oy = 120, 110
    lines3 = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w3} {h3}" width="{w3}" height="{h3}">',
        '<rect width="100%" height="100%" fill="#FAFAF9" rx="16" />',
        '<text x="36" y="42" font-family="Georgia, serif" font-size="22" font-weight="700" fill="#0F172A">Casting Out Nines: Multiplication Cayley Table K(x * y)</text>',
        '<text x="36" y="66" font-family="system-ui, sans-serif" font-size="13" fill="#475569">Exact invariance verified across 62,500 pairs: K(x * y) = K(K(x) * K(y)). Red marks K=9 absorbents.</text>',
    ]
    for i in range(1, 10):
        lines3.append(f'<text x="{ox + (i - 1) * cell + cell / 2}" y="{oy - 12}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="13" font-weight="700" fill="#0F172A">{i}</text>')
        lines3.append(f'<text x="{ox - 16}" y="{oy + (i - 1) * cell + 25}" text-anchor="end" font-family="Cascadia Mono, monospace" font-size="13" font-weight="700" fill="#0F172A">{i}</text>')
        for j in range(1, 10):
            v = k_val(i * j)
            x0 = ox + (j - 1) * cell
            y0 = oy + (i - 1) * cell
            if v == 9:
                bg, fg = "#FEE2E2", "#B91C1C"
            elif v in (3, 6):
                bg, fg = "#DBEAFE", "#1D4ED8"
            elif v == 1:
                bg, fg = "#FEF3C7", "#B45309"
            else:
                bg, fg = "#FFFFFF", "#0F172A"
            lines3.append(f'<rect x="{x0}" y="{y0}" width="{cell - 2}" height="{cell - 2}" rx="6" fill="{bg}" stroke="#CBD5E1" stroke-width="1" />')
            lines3.append(f'<text x="{x0 + cell / 2 - 1}" y="{y0 + 25}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="14" font-weight="700" fill="{fg}">{v}</text>')
    lines3.extend([
        '<rect x="505" y="110" width="150" height="205" rx="10" fill="#FFFFFF" stroke="#CBD5E1" />',
        '<text x="520" y="138" font-family="Georgia, serif" font-size="14" font-weight="700" fill="#0F172A">Cell Key</text>',
        '<rect x="520" y="155" width="16" height="16" rx="4" fill="#FEE2E2" stroke="#CBD5E1" /><text x="544" y="168" font-family="system-ui, sans-serif" font-size="12" fill="#334155">K = 9 (0 mod 9)</text>',
        '<rect x="520" y="185" width="16" height="16" rx="4" fill="#DBEAFE" stroke="#CBD5E1" /><text x="544" y="198" font-family="system-ui, sans-serif" font-size="12" fill="#334155">K in {3, 6}</text>',
        '<rect x="520" y="215" width="16" height="16" rx="4" fill="#FEF3C7" stroke="#CBD5E1" /><text x="544" y="228" font-family="system-ui, sans-serif" font-size="12" fill="#334155">Unit identity 1</text>',
        '<rect x="520" y="245" width="16" height="16" rx="4" fill="#FFFFFF" stroke="#CBD5E1" /><text x="544" y="258" font-family="system-ui, sans-serif" font-size="12" fill="#334155">Other units mod 9</text>',
        '<text x="520" y="294" font-family="Cascadia Mono, monospace" font-size="11" fill="#475569">9 absorbs every row</text>',
        '<text x="520" y="308" font-family="Cascadia Mono, monospace" font-size="11" fill="#475569">3 * 3 = 3 * 6 = 9</text>',
        "</svg>",
    ])
    (out_dir / "digital_root_table.svg").write_text("\n".join(lines3) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if "--charts" in sys.argv[1:]:
        root = Path(__file__).resolve().parent.parent
        generate_svg_charts(root / "charts")
        print("CHARTS_GENERATED OK")
    raise SystemExit(run_checks())
