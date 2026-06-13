from multiprocessing import Pool, cpu_count
import gmpy2

gmpy2.get_context().precision = 99999999999999999


def bs(a, b):
    if b - a == 1:
        if a == 0:
            P = Q = 1
        else:
            P = (6*a-5)*(2*a-1)*(6*a-1)
            Q = a*a*a * 10939058860032000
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


def compute_pi(digits):
    terms = digits // 14 + 1

    P, Q, T = bs(0, terms)

    one_sq = gmpy2.mpz(10005)
    sqrt_c = gmpy2.isqrt(one_sq * (10 ** (2 * digits)))

    pi = (426880 * sqrt_c * Q) // T

    return pi


if __name__ == "__main__":
    digits = 100000

    pi = compute_pi(digits)

    pi_str = str(pi)

    print(pi_str[0] + "." + pi_str[1:])
