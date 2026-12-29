# Speech Encryption using a 6D Hyperchaotic PRNG and Dynamic S-Box (STM32H755)

Embedded C implementation of a speech encryption scheme on the **NUCLEO-H755ZI-Q** (Cortex-M7). A 6D hyperchaotic system, solved with RK4, drives a 32-bit pseudo-random generator, a per-sample 16-bit key and a new 8-bit S-box for every 4096-sample frame.

> Academic research prototype. It is **not** suitable for protecting real communications. See [Limitations](docs/04-limitations.md).

![Block diagram](assets/block-diagram.png)

## Highlights

| Item | Result |
|---|---|
| Lyapunov exponents (RK4) | two positive: 0.7233, 0.0292 |
| NIST SP 800-22, raw PRNG output (RK4) | passed the pass-rate thresholds |
| Adjacent-sample correlation | 0.98 original, about 0.005 encrypted |
| Entropy of 16-bit samples (3 s clip) | 12.30 original, 15.43 encrypted |
| Decryption | sample-exact on the recorded test |
| Encryption speed at 180 MHz | 0.578 Mbps (includes PRNG) |
| Memory | 39.07 KB flash, 27.27 KB RAM_D1 |

## How it works

1. The PC sends a frame of 4096 16-bit samples over UART.
2. The STM32 derives a seed from the frame and shuffles an S-box (Fisher-Yates).
3. Each sample goes through key XOR, byte substitution and key mixing.
4. A chaining pass links each output sample to the previous one.
5. The board returns the S-box, timing counts, encrypted frame and decrypted frame.

## Repository layout

    firmware/     STM32CubeIDE project (dual-core H755)
    host/         Python script that talks to the board
    analysis/     security, S-box and PRNG analysis
    simulation/   Lyapunov exponent scripts (Euler, RK4)
    results/      NIST reports and S-box data
    docs/         project reports
    assets/       figures

## Reports

- [Design](docs/01-design.md)
- [Results](docs/02-results.md)
- [Build and run](docs/03-setup.md)
- [Limitations and future work](docs/04-limitations.md)

## Hardware

![Experimental setup](assets/setup.jpg)

## Team

Kumar Rishi, Rohan Kumar Singh, Siddhant Gaurav Mishra, Aditya Goswami

Supervisor: Dr. Balraj Singh. Co-supervisor: Dr. Mangal Deep Gupta.

B.Tech final year project, Electronics and Communication Engineering, UIET, Babasaheb Bhimrao Ambedkar University, Lucknow (2026).
