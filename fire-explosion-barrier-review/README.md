# When Barriers Fail: Four Flammable-Release Incidents and Screening Calculations for a High-Pressure Gas Leak

**Author:** Kezia Quarm, B.Tech Petroleum Engineering (First Class Honours), Takoradi Technical University, Ghana
**Date:** December 2026
**Type:** Literature-based case study with illustrative calculations. It reports **no new experimental or plant data** and has not been peer reviewed.

## What this is

Large fires and explosions in oil and gas seldom come from one failure. This paper:

1. Compares four incidents (Piper Alpha 1988, BP Texas City 2005, the Takoradi LPG explosion of May 2017 and the Atomic Junction explosions of October 2017) by the task under way, the release and the barrier layers that the sources document as failed.
2. Adds three screening calculations for a **hypothetical** methane leak: choked release rate through a small hole, gas build-up in a ventilated enclosure, and jet-fire heat output.
3. Names the modelling that would come next (gas jet and cloud simulation, explosion overpressure, detection and evacuation timing), which is the direction of my graduate study in fire safety engineering.

It sits beside the blog post [How Fires and Explosions Happen in Oil and Gas, and What Stops Them](https://keziaquarm6.github.io/Offshore-valve-corrosion-management/fire-explosion-hazards.html), which is a plain-language learner's guide. This paper is the more formal version.

## Contents

| Path | What it holds |
| --- | --- |
| `fire_explosion_barrier_review.pdf` | The paper (6 pages) |
| `fire_explosion_barrier_review.tex` | LaTeX source |
| `calculations/barrier_calcs.py` | Python script that reproduces every number and the figure |
| `data/` | Result tables as CSV |
| `figures/release_and_buildup.png` | The figure used in the paper |

## Reproduce the calculations

```bash
pip install -r requirements.txt
python calculations/barrier_calcs.py
```

The inputs (gas properties, hole sizes, pressures, enclosure volume, ventilation rates, alarm level) sit at the top of the script, so you can change them and rerun.

## Important notes

- The enclosure, pressures, hole sizes, ventilation rates and the 20 % of LEL alarm level are **assumed examples**. No data from any real plant were used.
- The equations are textbook relations, simplified on purpose: ideal gas, discharge coefficient of 1.0 (an upper estimate), a constant release rate and a well-mixed enclosure. They are **not** dispersion modelling, CFD, explosion modelling or a quantitative risk assessment.
- The Piper Alpha and Texas City facts are taken from institutional summaries of the public inquiry and the Chemical Safety Board investigation. The two Ghanaian accounts rest on a government statement and press reports; casualty figures and the cause of the Takoradi explosion differ between sources. The paper says so wherever it matters.
- I have not investigated an incident or designed a protection system. Nothing here should be used for field decisions.

## Status

Self-directed study written alongside graduate applications. Corrections from people who work in process safety are welcome through GitHub issues.
