
from pathlib import Path

import pandas as pd

from modules.failover_comparison import run_failover_comparison


SCENARIOS = [
    "gradual_degradation",
    "brief_fade",
    "sudden_failure",
    "fluctuating_signal",
]

DURATION = 60
PACKETS_PER_SECOND = 40
NUMBER_OF_TRIALS = 30

records = []

for scenario in SCENARIOS:
    for seed in range(NUMBER_OF_TRIALS):

        trace, results, summary = run_failover_comparison(
            scenario=scenario,
            duration=DURATION,
            seed=seed,
            packets_per_second=PACKETS_PER_SECOND,
        )

        summary = summary.copy()
        summary["scenario"] = scenario
        summary["seed"] = seed

        records.append(summary)

all_results = pd.concat(records, ignore_index=True)

metrics = [
    "packet_delivery_ratio_percent",
    "downtime_seconds",
    "availability_percent",
    "switches",
]

research_summary = (
    all_results
    .groupby(["scenario", "strategy"])[metrics]
    .agg(["mean", "std"])
    .round(3)
)

research_summary.columns = [
    f"{metric}_{statistic}"
    for metric, statistic in research_summary.columns
]

research_summary = research_summary.reset_index()

output = Path("results")
output.mkdir(exist_ok=True)

all_results.to_csv(
    output / "research_all_trials.csv",
    index=False,
)

research_summary.to_csv(
    output / "research_summary.csv",
    index=False,
)

print("\nRESEARCH RESULTS ACROSS MULTIPLE TRIALS\n")
print(research_summary.to_string(index=False))
print("\nResults saved in the results folder.")
