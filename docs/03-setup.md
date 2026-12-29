# Build and run

## You need

- NUCLEO-H755ZI-Q board and USB cable
- STM32CubeIDE (project generated with CubeMX 6.17.0, firmware package H7 V1.12.1)
- Python 3

## Flash the firmware

1. In STM32CubeIDE choose File > Import > Existing Projects into Workspace.
2. Select `firmware/AudioEncryption`, tick "Search for nested projects", and import the CM7 and CM4 projects.
3. Build both and flash the board. The application logic runs on the CM7.

The committed clock setting is 180 MHz.

## Run the host script

    pip install -r requirements.txt

1. In `host/senders.py`, set `PORT` to your board's COM port.
2. Set `CPU_FREQ` to match the firmware clock.
3. Run `python host/senders.py` and choose a 32 kHz WAV file.
4. Press the board's reset button before each new run, so that its PRNG restarts from the initial state.

The script writes `encrypted.wav`, `decrypted.wav`, `signals.csv` and `sbox_full.txt` into the current folder.

## Analyse

Run these from the folder that holds those output files:

    python analysis/security_metrics.py
    python analysis/signal_plots.py
    python analysis/sbox_analysis.py

`security_metrics.py` may be slow because of the approximate-entropy calculation. `prng_plots.py` needs `prng.txt` from the firmware debug mode (see Limitations).

Simulation: `python simulation/lyapunov_rk4.py`
