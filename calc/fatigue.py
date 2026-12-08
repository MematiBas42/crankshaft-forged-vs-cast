"""Stress-life model of Williams & Fatemi (2007, Report I, Sec. 4.3):
Basquin line from specimen data, notched line through sigma_f' at one reversal
and S_f/K_f at 2e6 reversals, modified Goodman mean-stress correction.
"""
import math

REV_KNEE = 2e6  # reversals at which the notch factor is applied (Report I)


def basquin_S(sf: float, b: float, N: float) -> float:
    """Fully reversed fatigue strength at N cycles (2N reversals)."""
    return sf * (2 * N) ** b


def notched_b(sf: float, b: float, Kf: float) -> float:
    s_knee = sf * REV_KNEE ** b / Kf
    return math.log(s_knee / sf) / math.log(REV_KNEE)


def mean_over_amp(R: float) -> float:
    return (1 + R) / (1 - R)


def kf(Kt: float, q: float) -> float:
    return 1 + q * (Kt - 1)


def life_notched_goodman(Sa, sf, b, Kf, Su, R) -> float:
    """Cycles to failure for local-nominal amplitude Sa at stress ratio R."""
    bn = notched_b(sf, b, Kf)
    denom = sf * (1 - mean_over_amp(R) * Sa / Su)
    if denom <= 0:
        return 0.0
    return 0.5 * (Sa / denom) ** (1 / bn)


def allowable_Sa(N, sf, b, Kf, Su, R) -> float:
    """Inverse of life_notched_goodman: Sa = sf / ((2N)^-bn + k sf / Su)."""
    bn = notched_b(sf, b, Kf)
    return sf / ((2 * N) ** (-bn) + mean_over_amp(R) * sf / Su)


def section_scale(Sa_strong: float, Sa_weak: float) -> float:
    """Linear scale factor on a bending section (Z ~ d^3) so the weaker material
    carries the same moment at its allowable stress."""
    return (Sa_strong / Sa_weak) ** (1 / 3)
