
import numpy as np
import math


def run_ber_snr_analysis(num_bits=100000):

    # Use a fixed random seed for reproducibility
    rng = np.random.default_rng(42)

    # Step 1: Generate random binary information
    bits = rng.integers(0, 2, num_bits)

    # Step 2: BPSK modulation
    # Bit 0 -> -1, Bit 1 -> +1
    symbols = 2 * bits - 1

    # Step 3: Define Eb/N0 values in dB
    ebn0_values = np.arange(0, 11, 2)

    simulated_ber = []
    theoretical_ber = []

    for ebn0_db in ebn0_values:

        # Step 4: Convert Eb/N0 from dB to linear
        ebn0_linear = 10 ** (ebn0_db / 10)

        # Step 5: Calculate AWGN standard deviation
        noise_std = np.sqrt(
            1 / (2 * ebn0_linear)
        )

        # Step 6: Generate Gaussian noise
        noise = rng.normal(
            loc=0,
            scale=noise_std,
            size=num_bits
        )

        # Step 7: Transmit through AWGN channel
        received_symbols = symbols + noise

        # Step 8: BPSK hard-decision detection
        detected_bits = (
            received_symbols > 0
        ).astype(int)

        # Step 9: Calculate simulated BER
        bit_errors = np.count_nonzero(
            bits != detected_bits
        )

        ber_simulated = bit_errors / num_bits

        simulated_ber.append(ber_simulated)

        # Step 10: Calculate theoretical BER
        # Coherent BPSK over an AWGN channel
        ber_theoretical = 0.5 * math.erfc(
            math.sqrt(ebn0_linear)
        )

        theoretical_ber.append(ber_theoretical)

    # Return both simulation and theoretical results
    return ebn0_values, simulated_ber, theoretical_ber


if __name__ == "__main__":

    snr_values, simulated, theoretical = (
        run_ber_snr_analysis()
    )

    print("BPSK BER: Simulation vs Theory")
    print("-" * 65)

    for db, sim, theory in zip(
        snr_values,
        simulated,
        theoretical
    ):

        print(
            f"Eb/N0 = {db:2d} dB | "
            f"Simulated BER = {sim:.8f} | "
            f"Theoretical BER = {theory:.8f}"
        )
