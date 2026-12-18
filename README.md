
# ✈️ AeroLink Nepal

### Air-to-Ground Communication and Surveillance Network Simulator

AeroLink Nepal is a Python-based simulation platform for studying aircraft-to-ground communication, wireless signal quality, packet transmission, and communication reliability.

It provides an interactive Streamlit dashboard to simulate different communication conditions and analyze system performance.

**Version:** 0.3  
**Project Type:** Educational and Research Simulation  
**Developed by:** Kriti Thapaliya

---

## Research Focus

### Performance Evaluation of Fixed and Adaptive Failover Strategies in a Simulated Air-to-Ground Communication System

Communication between aircraft and ground stations can become unreliable when wireless signals weaken or links fail.

A backup communication link can help restore connectivity. However, switching too late may increase data loss, while unnecessary switching can cause additional interruptions.

This research compares two methods:

**1. Fixed-Delay Failover**

Switches to a backup link after a predefined waiting period following link failure or severe signal degradation.

**2. Signal-Quality-Based Adaptive Failover**

Monitors signal quality and uses predefined thresholds, confirmation time, and hysteresis to determine when switching is needed.

The main objective is to evaluate how both strategies perform under different simulated communication conditions.

---

## Engineering Modules

AeroLink Nepal includes seven modules:

| Module | Description |
|---|---|
| Digital Communication | BPSK modulation, AWGN noise, BER analysis, and forward error correction |
| Wireless Link Analyzer | Free-space path loss, received power, SNR, and link margin |
| Network Monitor | Packet loss, latency, jitter, and throughput simulation |
| Aircraft Surveillance | Simulated aircraft movement and position tracking |
| Reliability and Failover | Backup-link selection, recovery time, and availability |
| Integrated System Simulation | Aircraft movement, wireless communication, packet delivery, and failover |
| Fixed vs Adaptive Failover Research | Performance comparison under different signal conditions |

---

## Research Methodology

The research simulation follows these steps:

1. Simulate aircraft movement and communication links.
2. Calculate wireless signal quality for primary and backup links.
3. Introduce signal degradation or communication failures.
4. Apply fixed-delay and adaptive failover strategies.
5. Simulate packet transmission and reception.
6. Measure packet delivery, downtime, availability, and switching frequency.
7. Compare the results under different communication conditions.

### Simulation Scenarios

The research evaluates four scenarios:

- **Gradual Degradation:** Signal quality decreases over time.
- **Brief Fade:** The signal experiences a temporary reduction.
- **Sudden Failure:** The primary communication link fails unexpectedly.
- **Fluctuating Signal:** Signal quality changes repeatedly.

---

## Research Experiments and Results

The project supports both individual comparisons and repeated-trial experiments.

### Repeated-Trial Experiment

The `run_research_trials.py` script performs 30 trials for each of the four scenarios.

This produces 120 paired trials and 240 strategy evaluations.

Each experiment compares:

- Packet Delivery Ratio (PDR)
- Communication Downtime
- Observed Availability
- Switching Frequency

### Preliminary Results

Average packet delivery ratio from 30 trials per scenario:

| Communication Scenario | Adaptive Failover | Fixed-Delay Failover |
|---|---:|---:|
| Brief Fade | 96.67% | 96.67% |
| Fluctuating Signal | 93.85% | 70.30% |
| Gradual Degradation | 95.92% | 81.42% |
| Sudden Failure | 93.33% | 91.67% |

Under the tested simulation settings, adaptive failover achieved higher packet delivery in three scenarios, while both methods performed equally during brief fading.

The results depend on the configured signal conditions, thresholds, and switching rules. They do not establish that one strategy is always superior.

---

## Technologies Used

- **Python** — Simulation and calculations
- **Streamlit** — Interactive dashboard
- **NumPy** — Numerical computations
- **Pandas** — Data processing and analysis
- **Matplotlib** — Graphs and visualizations
- **Git and GitHub** — Version control

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Kriti2025/Aerolink-Nepal.git
cd Aerolink-Nepal
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run AeroLink Nepal

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

http://localhost:8501

---

## Running the Research Experiments

### Single Comparison

In the Streamlit dashboard:

1. Select **Research: Fixed vs Adaptive Failover**.
2. Choose a communication scenario.
3. Configure the simulation settings.
4. Click **Run Fixed vs Adaptive Comparison**.
5. View the results table and graphs.

### Repeated-Trial Comparison

Run the following command:

```bash
python run_research_trials.py
```

The experiment generates:

- `results/research_all_trials.csv`
- `results/research_summary.csv`

The Streamlit dashboard displays the repeated-trial results when the summary CSV exists.

### Run Automated Tests

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## Research Significance

AeroLink Nepal provides a low-cost and reproducible environment for studying communication recovery without requiring physical aircraft or radio equipment.

The project helps examine how different failover decisions affect successful data delivery and communication continuity.

The findings may support further research into reliable wireless communication systems.

---

## Limitations and Future Improvements

The current platform uses simulated aircraft movement, simplified wireless channel models, and assumed switching parameters.

The two failover strategies use different signal-quality thresholds and decision rules. Therefore, the results compare the implemented strategies rather than isolating switching delay alone.

Future improvements may include:

- More realistic signal fading and interference
- Multiple backup communication links
- Different failover thresholds and algorithms
- Real-world wireless measurements
- Hardware-based testing and validation

**Note:** AeroLink Nepal is a software-based research prototype. It is not intended for operational aviation communication or safety-critical use.

---

## Author

**Kriti Thapaliya**

Department of Electronics, Information and Communication Engineering  
Kathmandu Engineering College, Nepal

**GitHub:** https://github.com/Kriti2025/Aerolink-Nepal
