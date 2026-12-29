import numpy as np
import matplotlib.pyplot as plt

# =============================
# LOAD PRNG DATA
# =============================
data = np.loadtxt('prng.txt', dtype=np.float64)

# =============================
# 1. PRNG SEQUENCE (TIME SERIES)
# =============================
plt.figure(figsize=(10, 4))
plt.plot(data[:2000])
plt.xlabel("Sample Index")
plt.ylabel("PRNG Value")
plt.title("PRNG Sequences (1st 2000 Sequences)")
plt.show()

# =============================
# 2. HISTOGRAM
# =============================
plt.figure(figsize=(10,4))
plt.hist(data, bins=50)
plt.xlabel("PRNG Value")
plt.ylabel("Frequency")
plt.title("PRNG Histogram Distribution")
plt.show()

# =============================
# 3. AUTOCORRELATION
# =============================
def autocorrelation(x):
    x = x - np.mean(x)  # remove DC only (NOT normalization)
    result = np.correlate(x, x, mode='full')
    return result[result.size // 2:]

auto_corr = autocorrelation(data)

# Normalize only autocorrelation scale (standard practice)
auto_corr = auto_corr / auto_corr[0]

plt.figure(figsize=(10,4))
plt.plot(auto_corr[:50])  # first 200 lags
plt.title("Autocorrelation of PRNG Sequence")
plt.xlabel("Lag")
plt.ylabel("Autocorrelation")
plt.show()
