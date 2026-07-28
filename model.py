"""
A film slate as a portfolio problem.

I built this to learn how film acquisition deals work, using MUBI's
2025/26 slate as the case study. See README.md and project_blueprint.txt
for the thinking and the caveats.

For each candidate title, choose
    SKIP | REV_SHARE | MINIMUM_GUARANTEE (MG)
to maximize expected portfolio net value subject to
    (1) an upfront cash budget,
    (2) release-slot capacity (operational bandwidth),
    (3) a cap on portfolio loss in the all-downside scenario.

Deal math (simplified on purpose, the real waterfall is messier):
    MG deal:    distributor pays the guarantee upfront and, having funded
                the risk, keeps the larger share of title value.
                net(s) = alpha_mg * V(s) - MG - pa_mg
    Rev-share:  little/no upfront; seller retains most upside.
                net(s) = alpha_rs * V(s) - pa_rs

V(s) = title's gross value to the distributor in scenario s (downside /
base / breakout), in $M: theatrical receipts share + streaming/subscriber
LTV + awards halo. All figures illustrative; public anchors noted inline.

Primary solver: CP SAT (Google OR Tools). Fallback: brute force over
all candidate portfolios, which doubles as a check on the CP SAT model.

Author: Aaditya Bahadkar
"""

from dataclasses import dataclass, field
from itertools import product

SCALE = 100  # work in $10k units so CP-SAT sees integers

# ---------------------------------------------------------------------------
# 1. Title universe : real MUBI 2025-26 slate archetypes.
#    Public anchors: Die My Love $24M MG vs ~$12.2M WW gross;
#    The Substance $12.5M MG vs $77M WW gross; Sentimental Value ~$21.7M WW;
#    Sirat ~$11.2M WW. Scenario values are the author's illustrative
#    estimates of total value to the distributor, NOT box office alone.
# ---------------------------------------------------------------------------

@dataclass
class Title:
    name: str
    archetype: str
    mg_ask: float            # $M, guarantee the seller would require
    v: tuple                 # (downside, base, breakout) gross value $M
    p: tuple                 # scenario probabilities
    pa_mg: float = 4.0       # $M P&A if we own the release (MG)
    pa_rs: float = 1.0       # $M P&A under rev-share
    alpha_mg: float = 0.75   # distributor share of value under MG
    alpha_rs: float = 0.35   # distributor share under rev-share
    # Market reality: competitive festival titles trade as MG auctions :
    # a pure rev-share offer does not win them. Quieter pickups offer both.
    deals_available: tuple = ("SKIP", "RS", "MG")

    def net(self, deal: str, s: int) -> float:
        if deal == "MG":
            return self.alpha_mg * self.v[s] - self.mg_ask - self.pa_mg
        if deal == "RS":
            return self.alpha_rs * self.v[s] - self.pa_rs
        return 0.0

    def ev(self, deal: str) -> float:
        return sum(pi * self.net(deal, s) for s, pi in enumerate(self.p))

    def upfront(self, deal: str) -> float:
        if deal == "MG":
            return self.mg_ask + self.pa_mg
        if deal == "RS":
            return self.pa_rs
        return 0.0


TITLES = [
    # Value includes streaming/subscriber LTV, not box office alone :
    # e.g. Die My Love's Dec-23 streaming debut + Golden Globe noms fed
    # the record Q1-2026 subscriber quarter.
    Title("Die My Love", "Prestige star vehicle (Cannes competition)",
          mg_ask=24.0, v=(18.0, 32.0, 55.0), p=(0.35, 0.45, 0.20),
          deals_available=("SKIP", "MG")),
    Title("Substance Style Swing", "Made up stand in: a genre film priced like The Substance was",
          mg_ask=12.5, v=(10.0, 30.0, 90.0), p=(0.30, 0.50, 0.20),
          deals_available=("SKIP", "MG")),
    Title("Sentimental Value", "Auteur awards play (Trier / long ovation)",
          mg_ask=10.0, v=(8.0, 20.0, 45.0), p=(0.30, 0.50, 0.20),
          deals_available=("SKIP", "MG")),
    Title("Sirat", "International arthouse crossover",
          mg_ask=4.0, v=(4.0, 10.0, 22.0), p=(0.30, 0.50, 0.20)),
    Title("The History of Sound", "US-rights fall release (pre-festival buy)",
          mg_ask=6.0, v=(5.0, 12.0, 25.0), p=(0.35, 0.45, 0.20)),
    Title("Restored Classics Package", "Library / retrospective catalog deal",
          mg_ask=1.0, v=(2.0, 3.5, 5.0), p=(0.20, 0.60, 0.20),
          pa_mg=0.5, pa_rs=0.2),
]

BUDGET = 60.0        # $M upfront cash (illustrative vs. $100M Sequoia raise)
MAX_RELEASES = 5     # operational capacity: programming/marketing bandwidth
LOSS_CAP = 15.0      # $M max acceptable loss if every title hits downside

DEALS = ("SKIP", "RS", "MG")


# ---------------------------------------------------------------------------
# 2. Fallback / verification solver: exhaustive enumeration.
#    216 candidate portfolios (2^3 x 3^3 available-deal combos) :
#    small enough to check every one.
# ---------------------------------------------------------------------------

def solve_enumerate(titles=TITLES, budget=BUDGET,
                    max_releases=MAX_RELEASES, loss_cap=LOSS_CAP):
    best, best_ev = None, float("-inf")
    for combo in product(*(t.deals_available for t in titles)):
        upfront = sum(t.upfront(d) for t, d in zip(titles, combo))
        releases = sum(d != "SKIP" for d in combo)
        worst = sum(t.net(d, 0) for t, d in zip(titles, combo))
        if upfront > budget or releases > max_releases or worst < -loss_cap:
            continue
        ev = sum(t.ev(d) for t, d in zip(titles, combo))
        if ev > best_ev:
            best, best_ev = combo, ev
    return best, best_ev


# ---------------------------------------------------------------------------
# 3. Primary solver: CP-SAT. Identical model, integer-scaled.
# ---------------------------------------------------------------------------

def solve_cpsat(titles=TITLES, budget=BUDGET,
                max_releases=MAX_RELEASES, loss_cap=LOSS_CAP):
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    n = len(titles)
    # x[i][d] = 1 if title i gets deal d; exactly one deal (incl. SKIP)
    x = [[m.NewBoolVar(f"x_{i}_{d}") for d in DEALS] for i in range(n)]
    for i in range(n):
        m.AddExactlyOne(x[i])
        for j, d in enumerate(DEALS):
            if d not in titles[i].deals_available:
                m.Add(x[i][j] == 0)

    def I(v):  # $M float -> integer $10k
        return round(v * SCALE)

    m.Add(sum(I(t.upfront(d)) * x[i][j]
              for i, t in enumerate(titles)
              for j, d in enumerate(DEALS)) <= I(budget))
    m.Add(sum(x[i][j] for i in range(n)
              for j, d in enumerate(DEALS) if d != "SKIP") <= max_releases)
    m.Add(sum(I(t.net(d, 0)) * x[i][j]
              for i, t in enumerate(titles)
              for j, d in enumerate(DEALS)) >= -I(loss_cap))
    m.Maximize(sum(I(t.ev(d)) * x[i][j]
                   for i, t in enumerate(titles)
                   for j, d in enumerate(DEALS)))

    solver = cp_model.CpSolver()
    status = solver.Solve(m)
    assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    combo = tuple(DEALS[j] for i in range(n)
                  for j in range(len(DEALS)) if solver.Value(x[i][j]))
    return combo, solver.ObjectiveValue() / SCALE


# ---------------------------------------------------------------------------
# 4. Reporting: optimal slate, per-title economics, and the risk sweep
#    (how the slate re-shapes as the loss cap tightens).
# ---------------------------------------------------------------------------

def breakeven_breakout(t: Title) -> float:
    """Breakout probability at which an MG deal turns EV-positive,
    holding the base-case probability fixed and shifting mass from
    downside to breakout. The 'implied conviction' priced into the MG."""
    cost = t.mg_ask + t.pa_mg
    p_base = t.p[1]
    lo, hi = t.v[0], t.v[2]
    # E[V] = lo*(1-p_base-c) + t.v[1]*p_base + hi*c  ;  need alpha_mg*E[V] = cost
    need = cost / t.alpha_mg
    c = (need - lo * (1 - p_base) - t.v[1] * p_base) / (hi - lo)
    return max(0.0, min(1.0, c))


def report(solver=solve_enumerate):
    combo, ev = solver()
    print(f"{'Title':<28}{'Deal':<6}{'Upfront':>9}{'EV':>8}{'Worst':>8}")
    for t, d in zip(TITLES, combo):
        print(f"{t.name:<28}{d:<6}{t.upfront(d):>9.1f}"
              f"{t.ev(d):>8.1f}{t.net(d, 0):>8.1f}")
    upfront = sum(t.upfront(d) for t, d in zip(TITLES, combo))
    worst = sum(t.net(d, 0) for t, d in zip(TITLES, combo))
    print(f"{'PORTFOLIO':<28}{'':<6}{upfront:>9.1f}{ev:>8.1f}{worst:>8.1f}")
    print(f"\nBudget used {upfront:.1f}/{BUDGET} $M | "
          f"worst-case {worst:.1f} vs cap -{LOSS_CAP} $M")

    print("\nRisk sweep: optimal slate vs. loss cap")
    print(f"{'cap':>6} {'EV':>7}  slate")
    for cap in (0, 5, 10, 15, 20, 30, 999):
        c, e = solve_enumerate(loss_cap=cap)
        slate = ", ".join(f"{t.name.split()[0]}:{d}"
                          for t, d in zip(TITLES, c) if d != "SKIP")
        print(f"{cap:>6} {e:>7.1f}  {slate}")

    print("\nImplied conviction: breakout probability needed for MG to clear")
    for t in TITLES:
        if "MG" in t.deals_available and "RS" not in t.deals_available:
            print(f"  {t.name:<24} assumed {t.p[2]:.0%} | "
                  f"breakeven {breakeven_breakout(t):.0%}")


if __name__ == "__main__":
    try:
        combo_cp, ev_cp = solve_cpsat()
        combo_en, ev_en = solve_enumerate()
        assert combo_cp == combo_en and abs(ev_cp - ev_en) < 0.05, \
            "CP-SAT and enumeration disagree"
        print("CP-SAT verified against exhaustive enumeration.\n")
    except ImportError:
        print("OR-Tools not installed; using exhaustive enumeration.\n")
    report()
