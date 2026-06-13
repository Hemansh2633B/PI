from multiprocessing import Pool, cpu_count
import gmpy2
import time

# ============================================================
# Binary Splitting
# ============================================================

C3_OVER_24 = 10939058860032000


def bs(a, b):
    if b - a == 1:

        if a == 0:
            P = Q = 1
        else:
            P = (6*a-5) * (2*a-1) * (6*a-1)
            Q = a*a*a * C3_OVER_24

        T = P * (13591409 + 545140134*a)

        if a & 1:
            T = -T

        return P, Q, T

    m = (a + b) // 2

    P1, Q1, T1 = bs(a, m)
    P2, Q2, T2 = bs(m, b)

    P = P1 * P2
    Q = Q1 * Q2
    T = T1 * Q2 + P1 * T2

    return P, Q, T


# ============================================================
# Worker
# ============================================================

def worker(args):
    start, end = args
    return bs(start, end)


# ============================================================
# Merge
# ============================================================

def merge(left, right):
    P1, Q1, T1 = left
    P2, Q2, T2 = right

    P = P1 * P2
    Q = Q1 * Q2
    T = T1 * Q2 + P1 * T2

    return P, Q, T


# ============================================================
# Compute Pi
# ============================================================

def compute_pi(digits):

    terms = digits // 14 + 1

    print(f"\nDigits Requested : {digits:,}")
    print(f"Terms Required   : {terms:,}")

    cores = cpu_count()

    print(f"CPU Cores        : {cores}")

    chunk = terms // cores

    ranges = []

    start = 0

    for i in range(cores):

        end = start + chunk

        if i == cores - 1:
            end = terms

        ranges.append((start, end))

        start = end

    t0 = time.time()

    with Pool(cores) as pool:
        results = pool.map(worker, ranges)

    print("Partial trees complete")

    while len(results) > 1:

        merged = []

        for i in range(0, len(results), 2):

            if i + 1 < len(results):
                merged.append(
                    merge(results[i], results[i + 1])
                )
            else:
                merged.append(results[i])

        results = merged

        print(f"Merging... {len(results)} trees remaining")

    P, Q, T = results[0]

    print("Computing sqrt...")

    one = gmpy2.mpz(10) ** digits

    sqrt_term = gmpy2.isqrt(10005 * one * one)

    print("Final division...")

    pi = (426880 * sqrt_term * Q) // T

    elapsed = time.time() - t0

    print(f"Finished in {elapsed:.2f} seconds")

    return str(pi)


# ============================================================
# Save Markdown
# ============================================================

def save_markdown(pi_digits, filename="pi.md"):

    print("Writing file...")

    with open(filename, "w", buffering=1024*1024) as f:

        f.write("# Pi\n\n")
        f.write(f"Digits: {len(pi_digits)-1:,}\n\n")
        f.write("```text\n")

        f.write(pi_digits[0] + ".\n")

        body = pi_digits[1:]

        chunk = 100

        for i in range(0, len(body), chunk):
            f.write(body[i:i+chunk] + "\n")

        f.write("```\n")

    print(f"Saved -> {filename}")


# ============================================================
# Main
# ============================================================

if __name__ == "__main__":

    DIGITS = 90_000_000_000_000

    # Examples:
    # 1_000
    # 100_000
    # 1_000_000
    # 10_000_000

    gmpy2.get_context().precision = DIGITS * 4

    pi_digits = compute_pi(DIGITS)

    save_markdown(
        pi_digits,
        f"pi_{DIGITS}_digits.md"
    )
