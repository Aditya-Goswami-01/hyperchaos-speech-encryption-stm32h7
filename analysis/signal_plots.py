import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import welch, spectrogram

# ===============================
# LOAD CSV
# ===============================
file_path = "signals.csv"   # <-- CHANGE

data = np.genfromtxt(file_path, delimiter=',', names=True)

orig = np.nan_to_num(data['original'])
enc  = np.nan_to_num(data['encrypted'])
dec  = np.nan_to_num(data['decrypted'])

# Sampling frequency (IMPORTANT)
fs = 32000   # <-- change if needed

# Time axis
t = np.arange(len(orig)) / fs

# ===============================
# COMMON PLOT SETTINGS
# ===============================


# ===============================
# 1. WAVEFORM PLOTS
# ===============================
def plot_wave(signal, title, filename):
    plt.figure(figsize=(10,4))
    plt.plot(t, signal)
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    

plot_wave(orig, "Original Speech Signal (Time Domain)", "wave_original.png")
plot_wave(enc,  "Encrypted Speech Signal (Time Domain)", "wave_encrypted.png")
plot_wave(dec,  "Decrypted Speech Signal (Time Domain)", "wave_decrypted.png")
# ===============================
# 5. SPECTROGRAM
# ===============================
def plot_spec(signal, title, filename):
    f, t_spec, Sxx = spectrogram(signal, fs=fs)

    plt.figure(figsize=(10,4))
    plt.pcolormesh(t_spec, f, 10*np.log10(Sxx + 1e-10))
    plt.ylabel("Frequency (Hz)")
    plt.xlabel("Time (seconds)")
    plt.title(title)
    plt.colorbar(label="Power (dB)")
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()
    plt.show()
    plt.show()
plot_spec(orig, "Spectrogram of Original Speech Signal", "spec_original.png")
plot_spec(enc,  "Spectrogram of Encrypted Speech Signal", "spec_encrypted.png")
plot_spec(dec,  "Spectrogram of Decrypted Speech Signal", "spec_decrypted.png")
def to_2d(signal, cols=256):
    rows = len(signal) // cols
    return signal[:rows*cols].reshape(rows, cols)

orig_2d = to_2d(orig)
enc_2d  = to_2d(enc)
dec_2d  = to_2d(dec)

# ===============================
# 2. HISTOGRAM
# ===============================
def plot_hist(signal, title, filename):
    plt.figure(figsize=(10,4))
    plt.hist(signal, bins=100, density=True)
    plt.xlabel("Amplitude")
    plt.ylabel("Probability Density")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()

plot_hist(orig, "Histogram of Original Speech Signal", "hist_original.png")
plot_hist(enc,  "Histogram of Encrypted Speech Signal", "hist_encrypted.png")
plot_hist(dec,  "Histogram of Decrypted Speech Signal", "hist_decrypted.png")


# ===============================
# 3. CORRELATION
# ===============================
def normalized_corr(x, y):
    x = (x - np.mean(x)) / (np.std(x) + 1e-10)
    y = (y - np.mean(y)) / (np.std(y) + 1e-10)
    return np.correlate(x, y, mode='full')

def plot_corr(x, y, title, filename):
    corr = normalized_corr(x, y)
    lags = np.arange(-len(x)+1, len(x))

    plt.figure(figsize=(10,4))
    plt.plot(lags, corr)
    plt.xlabel("Lag (samples)")
    plt.ylabel("Correlation")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()

plot_corr(orig, enc, "Correlation: Original vs Encrypted", "corr_orig_enc.png")
plot_corr(orig, dec, "Correlation: Original vs Decrypted", "corr_orig_dec.png")


# ===============================
# 4. POWER SPECTRAL DENSITY
# ===============================
def plot_psd(signal, title, filename):
    f, Pxx = welch(signal, fs=fs, nperseg=1024)

    plt.figure(figsize=(10,4))
    plt.semilogy(f, Pxx)
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Power/Frequency (dB/Hz)")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()

plot_psd(orig, "PSD of Original Speech Signal", "psd_original.png")
plot_psd(enc,  "PSD of Encrypted Speech Signal", "psd_encrypted.png")
plot_psd(dec,  "PSD of Decrypted Speech Signal", "psd_decrypted.png")




# ===============================
# CORRELATION FUNCTION
# ===============================
def corr_coeff(x, y):
    x = x.flatten()
    y = y.flatten()

    mean_x = np.mean(x)
    mean_y = np.mean(y)

    num = np.sum((x - mean_x)*(y - mean_y))
    den = np.sqrt(np.sum((x - mean_x)**2) * np.sum((y - mean_y)**2) + 1e-10)

    return num / den


# ===============================
# GET PAIRS
# ===============================
def get_pairs(mat, mode='horizontal'):
    if mode == 'horizontal':
        return mat[:, :-1], mat[:, 1:]
    elif mode == 'vertical':
        return mat[:-1, :], mat[1:, :]
    elif mode == 'diagonal':
        return mat[:-1, :-1], mat[1:, 1:]


# ===============================
# PLOT FUNCTION
# ===============================
def plot_corr_scatter(mat, title, filename):
    modes = ['horizontal', 'vertical', 'diagonal']

    for mode in modes:
        x, y = get_pairs(mat, mode)
        r = corr_coeff(x, y)

        plt.figure(figsize=(10,4))
        plt.scatter(x.flatten(), y.flatten(), s=1)
        plt.xlabel("Pixel Value (i)")
        plt.ylabel("Pixel Value (i+1)")
        plt.title(f"{title} - {mode.capitalize()} Correlation\nr = {r:.5f}")
        plt.tight_layout()
        plt.savefig(f"{filename}_{mode}.png", dpi=300)
        plt.show()


# ===============================
# RUN FOR ALL SIGNALS
# ===============================
plot_corr_scatter(orig_2d, "Original Signal", "orig_corr")
plot_corr_scatter(enc_2d,  "Encrypted Signal", "enc_corr")
plot_corr_scatter(dec_2d,  "Decrypted Signal", "dec_corr")
