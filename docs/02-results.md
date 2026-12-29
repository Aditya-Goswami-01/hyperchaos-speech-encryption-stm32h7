# Results

Test signal: mono speech, 32 kHz, 16-bit, 3 s (96,000 samples, padded to 24 frames).

## Signal analysis

Original, encrypted and decrypted, top to bottom.

![Waveforms](../assets/waveforms.png)
![Histograms](../assets/histograms.png)
![Correlation](../assets/correlation.png)
![Spectrograms](../assets/spectrograms.png)
![PSD](../assets/psd.png)

## Security metrics (original vs encrypted)

Computed with `analysis/security_metrics.py`, on samples normalised to [-1, 1].

| Metric | Value |
|---|---|
| Correlation coefficient | -0.0050 |
| Entropy, original / encrypted | 12.296 / 15.430 bits |
| SSIM | -7.7e-5 |
| Segmental SNR | -15.41 dB |
| UACI | 25.63 % |
| LPC log-likelihood ratio | 5.93 |
| Power, original / encrypted | 0.0209 / 0.3353 |

A uniformly random 16-bit signal of 96,000 samples also measures about 15.43 bits, so the encrypted entropy is at the expected level for this length.

Decrypted samples are identical to the originals.

## NIST SP 800-22 (100 streams of 1,000,000 bits)

RK4 run, raw PRNG output:

| Test | p-value | Proportion |
|---|---|---|
| Frequency | 0.514124 | 99/100 |
| Block frequency | 0.897763 | 98/100 |
| Cumulative sums | 0.779188 | 98/100 |
| Runs | 0.075719 | 97/100 |
| Longest run | 0.474986 | 100/100 |
| Rank | 0.678686 | 98/100 |
| FFT | 0.779188 | 99/100 |
| Non-overlapping template (one of many) | 0.924076 | 100/100 |
| Overlapping template | 0.657933 | 98/100 |
| Universal | 0.955835 | 99/100 |
| Approximate entropy | 0.554420 | 99/100 |
| Random excursions (one of 8) | 0.654467 | 69/69 |
| Random excursions variant (one of 18) | 0.922036 | 68/69 |
| Serial (two) | 0.202268, 0.955835 | 99/100, 100/100 |
| Linear complexity | 0.080519 | 100/100 |

Full reports are in [results/nist](../results/nist). The two labelled Euler runs also meet the thresholds. One further unlabelled run has a single template test at 95/100 (threshold 96).

## S-box quality (first three frames)

| S-box | Nonlinearity min / avg / max | SAC min / avg / max | BIC-NL avg |
|---|---|---|---|
| A | 98 / 103.25 / 106 | 0.375 / 0.492 / 0.609 | 103.43 |
| B | 98 / 102.50 / 108 | 0.438 / 0.507 / 0.609 | 103.57 |
| C | 96 / 104.25 / 106 | 0.391 / 0.508 / 0.594 | 103.50 |

All three are bijective. For reference, the AES S-box has nonlinearity 112.

## Performance (24 frames)

| Clock | PRNG | Encryption | x real time (0.512 Mbps) |
|---|---|---|---|
| 84 MHz | 0.558 Mbps | 0.269 Mbps | 0.53 |
| 90 MHz | 0.597 Mbps | 0.289 Mbps | 0.56 |
| 120 MHz | 0.797 Mbps | 0.385 Mbps | 0.75 |
| 180 MHz | 1.195 Mbps | 0.578 Mbps | 1.13 |

Encryption time includes the PRNG, which takes about 97 % of it. Only the 180 MHz setting encrypts faster than 32 kHz speech arrives, before counting decryption and UART transfer.

## Power (measured at the IDD jumper)

| Clock | Current | Power at 3.3 V |
|---|---|---|
| 84 MHz | 12.9 mA | 42.57 mW |
| 90 MHz | 13.7 mA | 45.21 mW |
| 120 MHz | 17.1 mA | 56.43 mW |
| 180 MHz | 24.9 mA | 82.17 mW |

## Memory

39.07 KB flash (3.82 % of the 1 MB used by this core) and 27.27 KB RAM_D1 (5.33 %).

![Memory](../assets/memory.png)
