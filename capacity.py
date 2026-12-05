#!/usr/bin/env python3
"""Reproduce the capacity table in README.md.

Block weight 4,000,000 WU; vsize = weight/4 = 1,000,000 vB.
Reference: BIP-141 (witness discount), BIP-341 (taproot sizes).
"""
import math


def varint(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    return 5


def pq_input_vb(sig: int, pk: int, base: int = 41, extra: int = 0) -> float:
    witness = 1 + varint(sig) + sig + varint(pk) + pk + extra
    return base + math.ceil(witness / 4)


def tx_vb(n_in: int, n_out: int, input_vb: float, out_vb: int = 31, overhead: float = 10.5) -> float:
    return overhead + n_in * input_vb + n_out * out_vb


SCHEMES = [
    # name, sig bytes, pk bytes, fixed input vB (None = compute), witness extra (P2MR leaf+control)
    ("P2WPKH baseline", 0, 0, 68, 0),
    ("P2TR key path", 0, 0, 57.5, 0),
    ("SHRINCS first spend", 324, 32, None, 0),
    ("Hybrid ECDSA+SHRINCS", 396, 65, None, 0),
    ("ML-DSA-44", 2420, 1312, None, 0),
    ("SLH-DSA-SHA2-128s", 7856, 32, None, 0),
]


def main() -> None:
    base_1 = tx_vb(1, 2, 68)
    base_2 = tx_vb(2, 2, 68)
    print(f"{'scheme':24s} {'input vB':>9s} {'1in2out':>9s} {'%':>7s} {'2in2out':>9s} {'%':>7s}")
    for name, sig, pk, fixed, extra in SCHEMES:
        iv = fixed if fixed is not None else pq_input_vb(sig, pk, extra=extra)
        t1, t2 = tx_vb(1, 2, iv), tx_vb(2, 2, iv)
        print(f"{name:24s} {iv:9.1f} {t1:9.1f} {100*base_1/t1:6.1f}% {t2:9.1f} {100*base_2/t2:6.1f}%")


if __name__ == "__main__":
    main()
