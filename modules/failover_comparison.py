
"""
AeroLink Nepal
Fixed-Delay vs Adaptive Failover Comparison

This module performs a software-based comparison
of two communication failover strategies.

The experiment uses:
- Simulated aircraft movement
- Two ground stations
- Wireless propagation and SNR
- BPSK bit-error probability
- Packet delivery
- Fixed-delay and adaptive switching

Results are synthetic and are not measurements
from a real aviation communication network.
"""

from pathlib import Path
import math

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from modules.aircraft_surveillance import (
    create_aircraft,
    update_aircraft_position,
)

from modules.wireless_link import (
    calculate_received_power,
    calculate_noise_power,
)

from modules.integrated_simulation import (
    calculate_distance_km,
    calculate_slant_range,
    calculate_bpsk_ber,
    calculate_packet_error_probability,
)


# ============================================================
# STEP 1: GENERATE COMMON COMMUNICATION CONDITIONS
# ============================================================

def build_channel_trace(
    scenario="gradual_degradation",
    duration=60,
    seed=42,
):
    """
    Generate the same aircraft movement and wireless
    conditions for both failover strategies.

    Independent ground-station locations and
    different assumed losses represent two links.
    """

    scenarios = (
        "gradual_degradation",
        "brief_fade",
        "sudden_failure",
        "fluctuating_signal",
    )

    if scenario not in scenarios:
        raise ValueError(
            f"Scenario must be one of {scenarios}"
        )

    if duration < 10:
        raise ValueError(
            "Duration must be at least 10 seconds."
        )

    rng = np.random.default_rng(seed)

    aircraft = create_aircraft(
        aircraft_id="AN101",
        latitude=27.70,
        longitude=85.45,
        altitude_m=3000,
        speed_kmh=360,
        heading_deg=90,
    )

    ground_stations = {
        "Primary": (27.70, 85.35),
        "Backup": (27.72, 85.30),
    }

    frequency_mhz = 120
    transmit_power_dbm = 30
    bandwidth_hz = 25000
    noise_figure_db = 5

    noise_power_dbm = calculate_noise_power(
        bandwidth_hz,
        noise_figure_db,
    )

    records = []

    for t in range(duration):

        if t > 0:
            aircraft = update_aircraft_position(
                aircraft,
                1,
            )

        snr_values = {}

        for link, (lat, lon) in ground_stations.items():

            horizontal_distance_km = (
                calculate_distance_km(
                    aircraft["latitude"],
                    aircraft["longitude"],
                    lat,
                    lon,
                )
            )

            slant_range_km = calculate_slant_range(
                horizontal_distance_km,
                aircraft["altitude_m"],
                0,
            )

            # Different assumed attenuation for each link
            additional_loss_db = (
                43 if link == "Primary" else 39
            )

            received_power_dbm = (
                calculate_received_power(
                    transmit_power_dbm,
                    slant_range_km,
                    frequency_mhz,
                    additional_loss_db=additional_loss_db,
                )
            )

            # Small simulated variation in link quality
            snr_values[link] = (
                received_power_dbm
                - noise_power_dbm
                + rng.normal(0, 0.5)
            )

        primary_available = True

        # --------------------------------------------
        # SCENARIO 1: GRADUAL SIGNAL DEGRADATION
        # --------------------------------------------

        if scenario == "gradual_degradation":

            extra_attenuation = min(
                24,
                max(0, t - 12) * 0.9,
            )

            snr_values["Primary"] -= extra_attenuation

        # --------------------------------------------
        # SCENARIO 2: TEMPORARY SIGNAL FADE
        # --------------------------------------------

        elif scenario == "brief_fade":

            if 24 <= t < 26:
                snr_values["Primary"] -= 20

        # --------------------------------------------
        # SCENARIO 3: SUDDEN PRIMARY FAILURE
        # --------------------------------------------

        elif scenario == "sudden_failure":

            if t >= 25:
                primary_available = False
                snr_values["Primary"] = -40.0

        # --------------------------------------------
        # SCENARIO 4: FLUCTUATING SIGNAL
        # --------------------------------------------

        elif scenario == "fluctuating_signal":

            if 20 <= t < 50:

                extra_attenuation = (
                    11
                    + 7 * math.sin(
                        (t - 20) * 1.3
                    )
                )

                snr_values["Primary"] -= (
                    extra_attenuation
                )

        records.append({
            "time_seconds": t,
            "primary_snr_db": snr_values["Primary"],
            "backup_snr_db": snr_values["Backup"],
            "primary_available": primary_available,
            "backup_available": True,
        })

    return pd.DataFrame(records)


# ============================================================
# STEP 2: IMPLEMENT THE FAILOVER CONTROLLERS
# ============================================================

def simulate_strategy(
    trace,
    strategy,
    packet_draws,
    switch_delay=2,
    fixed_wait=3,
    adaptive_confirm=2,
    trigger_snr=8,
    return_snr=12,
    backup_min_snr=8,
):
    """
    Fixed-delay:
        Reacts to a hard failure after a fixed wait.

    Adaptive:
        Responds to sustained poor signal quality.

    Both use the same physical switching delay.
    """

    if strategy not in (
        "Fixed-delay",
        "Adaptive",
    ):
        raise ValueError("Unknown strategy.")

    if (
        switch_delay < 0
        or fixed_wait < 0
        or adaptive_confirm < 0
    ):
        raise ValueError(
            "Delays cannot be negative."
        )

    active_link = "Primary"

    pending_link = None
    ready_at = None

    bad_since = None
    good_since = None

    switching_count = 0

    records = []

    for i, row in trace.iterrows():

        t = int(row["time_seconds"])

        primary_snr = float(
            row["primary_snr_db"]
        )

        backup_snr = float(
            row["backup_snr_db"]
        )

        primary_available = bool(
            row["primary_available"]
        )

        backup_available = bool(
            row["backup_available"]
        )

        # --------------------------------------------
        # COMPLETE A PENDING LINK SWITCH
        # --------------------------------------------

        if (
            pending_link is not None
            and t >= ready_at
        ):

            active_link = pending_link
            pending_link = None

            switching_count += 1

        # --------------------------------------------
        # DECIDE WHEN TO LEAVE THE PRIMARY LINK
        # --------------------------------------------

        if (
            pending_link is None
            and active_link == "Primary"
        ):

            if strategy == "Fixed-delay":

                # Hard failure only
                condition = (
                    not primary_available
                    or primary_snr < 0
                )

                confirmation_time = fixed_wait

            else:

                # Adaptive quality-based decision
                condition = (
                    not primary_available
                    or primary_snr < trigger_snr
                )

                confirmation_time = adaptive_confirm

            # Never switch to an unusable backup
            condition = (
                condition
                and backup_available
                and backup_snr >= backup_min_snr
            )

            if condition:

                if bad_since is None:
                    bad_since = t

                if (
                    t - bad_since
                    >= confirmation_time
                ):

                    pending_link = "Backup"

                    ready_at = (
                        t + switch_delay
                    )

                    bad_since = None

            else:

                bad_since = None

        # --------------------------------------------
        # ADAPTIVE RETURN TO PRIMARY
        # --------------------------------------------

        elif (
            pending_link is None
            and active_link == "Backup"
            and strategy == "Adaptive"
        ):

            recovered = (
                primary_available
                and primary_snr >= return_snr
                and primary_snr >= backup_snr + 2
            )

            if recovered:

                if good_since is None:
                    good_since = t

                if (
                    t - good_since
                    >= adaptive_confirm
                ):

                    pending_link = "Primary"

                    ready_at = (
                        t + switch_delay
                    )

                    good_since = None

            else:

                good_since = None

        # --------------------------------------------
        # DETERMINE COMMUNICATION AVAILABILITY
        # --------------------------------------------

        if pending_link is not None:
            selected_link = "Unavailable"

        else:
            selected_link = active_link

        operational = (
            (
                selected_link == "Primary"
                and primary_available
                and primary_snr >= 0
            )
            or
            (
                selected_link == "Backup"
                and backup_available
                and backup_snr >= 0
            )
        )

        # --------------------------------------------
        # SIMULATE PACKET DELIVERY
        # --------------------------------------------

        packets_sent = packet_draws.shape[2]
        packets_received = 0

        if operational:

            if selected_link == "Primary":

                link_index = 0
                active_snr = primary_snr

            else:

                link_index = 1
                active_snr = backup_snr

            # Assumed noise bandwidth = 25 kHz
            # Assumed information bit rate = 25 kbps
            # Under this assumption, Eb/N0 = SNR in dB

            ebn0_db = (
                active_snr
                + 10 * math.log10(
                    25000 / 25000
                )
            )

            bit_error_rate = calculate_bpsk_ber(
                ebn0_db
            )

            packet_error_probability = (
                calculate_packet_error_probability(
                    bit_error_rate,
                    32,
                )
            )

            random_values = packet_draws[
                i,
                link_index,
            ]

            packets_received = int(
                np.count_nonzero(
                    random_values
                    >= packet_error_probability
                )
            )

        records.append({
            "time_seconds": t,
            "strategy": strategy,
            "active_link": selected_link,
            "service_available": int(
                operational
            ),
            "packets_sent": packets_sent,
            "packets_received": packets_received,
            "switch_count_cumulative": switching_count,
        })

    return pd.DataFrame(records)


# ============================================================
# STEP 3: RUN BOTH STRATEGIES UNDER SAME CONDITIONS
# ============================================================

def run_failover_comparison(
    scenario="gradual_degradation",
    duration=60,
    seed=42,
    packets_per_second=40,
):
    """
    Returns:
        channel_trace
        time_series_results
        performance_summary
    """

    if packets_per_second < 1:
        raise ValueError(
            "Packet rate must be positive."
        )

    trace = build_channel_trace(
        scenario=scenario,
        duration=duration,
        seed=seed,
    )

    rng = np.random.default_rng(
        seed + 1000
    )

    # Common random numbers for fair comparison
    packet_draws = rng.random((
        len(trace),
        2,
        packets_per_second,
    ))

    fixed_results = simulate_strategy(
        trace,
        "Fixed-delay",
        packet_draws,
    )

    adaptive_results = simulate_strategy(
        trace,
        "Adaptive",
        packet_draws,
    )

    results = pd.concat(
        [
            fixed_results,
            adaptive_results,
        ],
        ignore_index=True,
    )

    # --------------------------------------------
    # PERFORMANCE METRICS
    # --------------------------------------------

    summary_records = []

    for strategy, data in results.groupby(
        "strategy",
        sort=False,
    ):

        total_sent = int(
            data["packets_sent"].sum()
        )

        total_received = int(
            data["packets_received"].sum()
        )

        available_seconds = int(
            data["service_available"].sum()
        )

        packet_delivery_ratio = (
            100 * total_received / total_sent
        )

        downtime = (
            duration - available_seconds
        )

        availability = (
            100 * available_seconds / duration
        )

        switching_count = int(
            data[
                "switch_count_cumulative"
            ].iloc[-1]
        )

        summary_records.append({
            "strategy": strategy,
            "packet_delivery_ratio_percent":
                packet_delivery_ratio,
            "downtime_seconds": downtime,
            "availability_percent": availability,
            "switches": switching_count,
        })

    summary = pd.DataFrame(
        summary_records
    )

    return trace, results, summary


# ============================================================
# STEP 4: GENERATE RESEARCH GRAPHS
# ============================================================

def plot_comparison(
    trace,
    results,
    scenario,
):
    """
    Generate:
    1. Signal-quality and switching timeline
    2. Packet delivery comparison
    """

    # --------------------------------------------
    # GRAPH 1: SNR AND LINK SWITCHING TIMELINE
    # --------------------------------------------

    fig1, (ax1, ax2) = plt.subplots(
        2,
        1,
        figsize=(10, 7),
        sharex=True,
    )

    ax1.plot(
        trace["time_seconds"],
        trace["primary_snr_db"],
        label="Primary SNR",
    )

    ax1.plot(
        trace["time_seconds"],
        trace["backup_snr_db"],
        label="Backup SNR",
    )

    ax1.axhline(
        8,
        linestyle=":",
        label="Adaptive Trigger: 8 dB",
    )

    ax1.set_ylabel("SNR (dB)")
    ax1.legend()
    ax1.grid(alpha=0.3)

    link_codes = {
        "Unavailable": 0,
        "Primary": 1,
        "Backup": 2,
    }

    for strategy, data in results.groupby(
        "strategy",
        sort=False,
    ):

        ax2.step(
            data["time_seconds"],
            data["active_link"].map(link_codes),
            where="post",
            label=strategy,
        )

    ax2.set_yticks(
        [0, 1, 2],
        [
            "Unavailable",
            "Primary",
            "Backup",
        ],
    )

    ax2.set_xlabel("Time (seconds)")
    ax2.set_ylabel("Selected Link")
    ax2.legend()
    ax2.grid(alpha=0.3)

    fig1.suptitle(
        f"Signal Quality and Failover: {scenario}"
    )

    fig1.tight_layout()

    # --------------------------------------------
    # GRAPH 2: PACKET DELIVERY
    # --------------------------------------------

    fig2, ax3 = plt.subplots(
        figsize=(10, 4)
    )

    for strategy, data in results.groupby(
        "strategy",
        sort=False,
    ):

        ax3.plot(
            data["time_seconds"],
            data["packets_received"],
            label=strategy,
        )

    ax3.set_title(
        f"Packet Delivery Comparison: {scenario}"
    )

    ax3.set_xlabel("Time (seconds)")
    ax3.set_ylabel("Packets Received per Second")

    ax3.legend()
    ax3.grid(alpha=0.3)

    fig2.tight_layout()

    return fig1, fig2


# ============================================================
# STEP 5: DIRECT EXECUTION AND EXPORT
# ============================================================

if __name__ == "__main__":

    scenario = "gradual_degradation"

    trace, results, summary = (
        run_failover_comparison(
            scenario=scenario
        )
    )

    print()
    print("=" * 60)
    print("AEROLINK NEPAL")
    print("FIXED-DELAY VS ADAPTIVE FAILOVER")
    print("=" * 60)

    print("Scenario:", scenario)
    print()

    print(
        summary.to_string(index=False)
    )

    # Create results folder if needed
    output_folder = Path("results")

    output_folder.mkdir(
        exist_ok=True
    )

    # Save numerical results
    trace.to_csv(
        output_folder / "failover_channel_trace.csv",
        index=False,
    )

    results.to_csv(
        output_folder / "failover_time_series.csv",
        index=False,
    )

    summary.to_csv(
        output_folder / "failover_summary.csv",
        index=False,
    )

    # Generate and save graphs
    fig1, fig2 = plot_comparison(
        trace,
        results,
        scenario,
    )

    fig1.savefig(
        output_folder / "failover_timeline.png",
        dpi=180,
    )

    fig2.savefig(
        output_folder / "failover_packet_delivery.png",
        dpi=180,
    )

    plt.show()
