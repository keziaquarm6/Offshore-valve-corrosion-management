"""Screening calculations for a flammable gas release (hypothetical example).

Three textbook relations, each simplified on purpose:
  1. Choked (sonic) mass flow of an ideal gas through a hole.
  2. Gas build-up in a well-mixed, mechanically ventilated enclosure.
  3. Heat release rate of a jet fire, assuming complete combustion.

Run:  python calculations/barrier_calcs.py
Writes CSV files to ../data and PNG figures to ../figures.
Inputs are at the top. Nothing here models a real plant.
"""
import math
import pathlib
import csv

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]

# ---- Inputs (methane stands in for natural gas) -----------------------------
R = 8.314            # J/(mol K), universal gas constant
M = 16.04e-3         # kg/mol, methane
GAMMA = 1.31         # heat capacity ratio of methane near ambient (textbook value)
T0 = 303.15          # K, 30 C ambient, hot-climate assumption
PA = 101325.0        # Pa, atmospheric pressure
CD = 1.0             # discharge coefficient: 1.0 gives an upper estimate
DHC = 50.0e6         # J/kg, lower heating value of methane (802.3 kJ/mol / 16.04 g/mol)
LEL = 0.05           # volume fraction, methane lower explosive limit in air (5 %)
ALARM = 0.20         # alarm at 20 % of LEL: an assumed example, set by site design
V = 1000.0           # m3, hypothetical enclosed module (e.g. 20 m x 10 m x 5 m)

HOLES_MM = [3, 6, 10, 25]               # equivalent hole diameters
PRESSURES_BARG = [10, 30, 70]           # upstream gauge pressures
ACH = [2, 6, 12]                        # air changes per hour (ventilation)
REF_MASS_FLOW = 30.0 / 30.0             # kg/s: 30 kg in 30 s (Piper Alpha, LPB 261)


def crit_ratio():
    """Upstream/ambient absolute pressure above which flow is choked."""
    return ((GAMMA + 1) / 2) ** (GAMMA / (GAMMA - 1))


def choked_mass_flow(d_mm, p_barg):
    """Choked mass flow, kg/s, Crowl and Louvar form with stagnation conditions."""
    p0 = PA + p_barg * 1e5
    area = math.pi * (d_mm * 1e-3) ** 2 / 4
    k = (GAMMA * M / (R * T0)) * (2 / (GAMMA + 1)) ** ((GAMMA + 1) / (GAMMA - 1))
    return CD * area * p0 * math.sqrt(k)


def gas_density_ambient():
    """kg/m3 of methane at ambient T and P (ideal gas)."""
    return PA * M / (R * T0)


def steady_fraction(q_gas, ach):
    """Steady volume fraction of gas in a well-mixed ventilated volume."""
    qv = ach * V / 3600.0
    return q_gas / (q_gas + qv)


def time_to_fraction(q_gas, ach, target):
    """Seconds to reach `target` volume fraction; inf if never reached."""
    qv = ach * V / 3600.0
    c_ss = q_gas / (q_gas + qv)
    if c_ss <= target:
        return math.inf
    return -(V / (q_gas + qv)) * math.log(1 - target / c_ss)


def hole_for_mass_flow(mdot, p_barg):
    """Hole diameter (mm) that gives `mdot` kg/s at the pressure."""
    unit = choked_mass_flow(1.0, p_barg)          # kg/s per 1 mm diameter squared
    return math.sqrt(mdot / unit)


def write_csv(path, header, rows):
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def compute():
    rho = gas_density_ambient()
    out = {"rho": rho, "crit": crit_ratio()}

    rows = []
    for p in PRESSURES_BARG:
        for d in HOLES_MM:
            m = choked_mass_flow(d, p)
            rows.append([p, d, round(m, 4), round(m / rho, 4),
                         round(m * DHC / 1e6, 2)])
    write_csv(ROOT / "data" / "release_rate_and_heat_output.csv",
              ["pressure_barg", "hole_mm", "mass_flow_kg_s",
               "volume_flow_m3_s_at_ambient", "jet_fire_heat_release_MW"], rows)
    out["release_rows"] = rows

    rows2 = []
    for n in ACH:
        for d in HOLES_MM:
            q = choked_mass_flow(d, 30) / rho
            c = steady_fraction(q, n)
            ta = time_to_fraction(q, n, ALARM * LEL)
            tl = time_to_fraction(q, n, LEL)
            rows2.append([30, d, n, round(100 * c / LEL, 1),
                          "never" if math.isinf(ta) else round(ta, 1),
                          "never" if math.isinf(tl) else round(tl, 1)])
    write_csv(ROOT / "data" / "enclosure_buildup_30barg.csv",
              ["pressure_barg", "hole_mm", "air_changes_per_hour",
               "steady_state_percent_of_LEL", "seconds_to_20pct_LEL",
               "seconds_to_100pct_LEL"], rows2)
    out["buildup_rows"] = rows2

    rows3 = [[p, round(hole_for_mass_flow(REF_MASS_FLOW, p), 2)]
             for p in PRESSURES_BARG]
    write_csv(ROOT / "data" / "hole_for_1_kg_per_s.csv",
              ["pressure_barg", "hole_mm_for_1_kg_s_methane"], rows3)
    out["ref_rows"] = rows3
    return out


def draw(out):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullFormatter
    figs = {}
    d = np.linspace(2, 30, 200)
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.3))

    def log_x(ax):
        ax.set_xscale("log")
        ax.set_xticks([3, 5, 10, 20])
        ax.set_xticklabels(["3", "5", "10", "20"])
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Hole diameter (mm)")

    ax = axs[0]
    for p in PRESSURES_BARG:
        ax.plot(d, [choked_mass_flow(x, p) for x in d], label=f"{p} bar(g)")
    ax.axhline(REF_MASS_FLOW, color="0.45", lw=0.8, ls="--",
               label="1 kg/s (30 kg in 30 s)")
    ax.set_yscale("log")
    ax.set_ylim(0.004, 80)
    ax.set_yticks([0.01, 0.1, 1, 10])
    ax.set_yticklabels(["0.01", "0.1", "1", "10"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    log_x(ax)
    ax.set_ylabel("Methane release rate (kg/s)")
    ax.set_title("Small holes release kg per second")
    ax.legend(loc="upper left")

    ax = axs[1]
    q30 = [choked_mass_flow(x, 30) / out["rho"] for x in d]
    for n in ACH:
        ax.plot(d, [100 * steady_fraction(q, n) / LEL for q in q30],
                label=f"{n} air changes/h")
    ax.axhline(100, color="0.2", lw=0.8)
    ax.axhline(100 * ALARM, color="0.45", lw=0.8, ls="--")
    ax.annotate("LEL", xy=(1.01, 100), xycoords=("axes fraction", "data"),
                va="center", color="0.2", annotation_clip=False)
    ax.annotate("Alarm\n(20 %\nof LEL)", xy=(1.01, 100 * ALARM),
                xycoords=("axes fraction", "data"), va="center",
                color="0.35", annotation_clip=False)
    ax.set_yscale("log")
    ax.set_ylim(1, 5000)
    ax.set_yticks([1, 10, 100, 1000])
    ax.set_yticklabels(["1", "10", "100", "1k"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    log_x(ax)
    ax.set_ylabel("Steady gas level (% of LEL)")
    ax.set_title("Larger leaks outrun ventilation")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3)
    fig.tight_layout()
    figs["release_and_buildup"] = fig
    return figs


def main():
    out = compute()
    print(f"Methane density at ambient: {out['rho']:.3f} kg/m3")
    print(f"Choked above upstream/ambient pressure ratio {out['crit']:.2f}")
    print("pressure_barg hole_mm kg/s  m3/s  MW")
    for r in out["release_rows"]:
        print(*r)
    print("buildup (30 bar(g)): hole_mm, ACH, %LEL_ss, s_to_20%LEL, s_to_LEL")
    for r in out["buildup_rows"]:
        print(*r[1:])
    print("hole for 1 kg/s:", out["ref_rows"])
    figs = draw(out)
    (ROOT / "figures").mkdir(exist_ok=True)
    for name, fig in figs.items():
        fig.savefig(ROOT / "figures" / f"{name}.png", dpi=300, bbox_inches="tight")
    return out, figs


if __name__ == "__main__":
    main()
