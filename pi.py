"""
Ramanujan's Pi Formula Implementation
======================================
Uses the formula discovered by Srinivasa Ramanujan (1914):

  1/π = (2√2 / 9801) * Σ(k=0 to ∞) [ (4k)! * (1103 + 26390k) ] / [ (k!)^4 * 396^(4k) ]

Each term adds roughly 8 correct decimal digits of π.
Uses Python's `decimal` module for arbitrary-precision arithmetic.
"""

from decimal import Decimal, getcontext
import math


def compute_pi_ramanujan(num_terms: int = 10, extra_precision: int = 10) -> Decimal:
    """
    Compute π using Ramanujan's series.

    Args:
        num_terms:       Number of series terms (each ≈ 8 new digits).
        extra_precision: Extra decimal digits added as a guard band.

    Returns:
        π as a high-precision Decimal.
    """
    # Set working precision high enough for the requested terms
    digits_needed = num_terms * 8 + extra_precision
    getcontext().prec = digits_needed + 20   # a little extra headroom

    # ── Constants (all in Decimal for full precision) ──────────────────────
    TWO   = Decimal(2)
    SQRT2 = TWO.sqrt()
    C     = TWO * SQRT2 / Decimal(9801)

    # ── Accumulate the series ───────────────────────────────────────────────
    series_sum = Decimal(0)

    # We compute (4k)! and (k!)^4 incrementally to avoid recomputing
    # factorial from scratch each iteration.
    #
    # Let:
    #   fact4k  = (4k)!          → multiply by (4k+1)(4k+2)(4k+3)(4k+4) each step
    #   factk4  = (k!)^4         → multiply by (k+1)^4 each step
    #   pow396  = 396^(4k)       → multiply by 396^4 each step
    #
    # At k=0 all three start at 1.

    fact4k  = Decimal(1)
    factk4  = Decimal(1)
    pow396  = Decimal(1)
    pow396_4 = Decimal(396 ** 4)   # 396^4, pre-computed once

    for k in range(num_terms):
        numerator   = fact4k * (Decimal(1103) + Decimal(26390) * k)
        denominator = factk4 * pow396
        series_sum += numerator / denominator

        # ── Update factorials and power for next iteration ────────────────
        base = 4 * k          # current 4k before incrementing k
        # (4(k+1))! = (4k+4)! = (4k)! * (4k+1)(4k+2)(4k+3)(4k+4)
        fact4k *= Decimal(
            (base + 1) * (base + 2) * (base + 3) * (base + 4)
        )
        # ((k+1)!)^4 = (k!)^4 * (k+1)^4
        factk4 *= Decimal(k + 1) ** 4
        # 396^(4(k+1)) = 396^(4k) * 396^4
        pow396 *= pow396_4

    # ── π = 1 / (C * series_sum) ────────────────────────────────────────────
    pi = Decimal(1) / (C * series_sum)
    return pi


# ── Demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  Ramanujan's Pi Formula")
    print("=" * 60)

    test_cases = [1, 5, 10, 20, 50]

    for terms in test_cases:
        pi_val   = compute_pi_ramanujan(num_terms=terms)
        pi_math  = Decimal(str(math.pi))          # reference (15–16 digits)
        digits   = terms * 8
        pi_str   = str(pi_val)

        print(f"\n  Terms : {terms:>3}  (~{digits} correct digits)")
        print(f"  π ≈    {pi_str[:digits + 2]}")

    # Full high-precision run
    print("\n" + "=" * 60)
    print("  High-precision run: 100 terms  (~800 digits)")
    print("=" * 60)
    pi_800 = compute_pi_ramanujan(num_terms=10000)
    pi_str = str(pi_800)

    # Print in chunks of 50 for readability
    chunk = 50
    print(f"\n  π = {pi_str[:2]}")
    body  = pi_str[2:]          # everything after "3."
    for i in range(0, min(800, len(body)), chunk):
        print(f"      {body[i:i+chunk]}")

    print(f"\n  Total digits shown: ~800")
    print("=" * 60)
