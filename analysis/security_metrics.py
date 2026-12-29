import numpy as np
import pandas as pd

# ===============================
# LOAD CSV
# ===============================
df = pd.read_csv("signals.csv")

orig = df['original'].values.astype(float)
enc  = df['encrypted'].values.astype(float)
dec  = df['decrypted'].values.astype(float)

eps = 1e-12

# ===============================
# NORMALIZATION [-1, 1]
# ===============================
def normalize_pm1(x):
    xmin = np.min(x)
    xmax = np.max(x)
    return 2*(x - xmin)/(xmax - xmin + eps) - 1

orig_n = normalize_pm1(orig)
enc_n  = normalize_pm1(enc)
dec_n  = normalize_pm1(dec)

# ===============================
# METRICS
# ===============================
def snr(x,y):
    return 10*np.log10((np.sum(x**2)+eps)/(np.sum((x-y)**2)+eps))

def entropy(x):
    vals, counts = np.unique(x, return_counts=True)
    p = counts / len(x)
    return -np.sum(p * np.log2(p + eps))

def correlation(x,y):
    xm, ym = np.mean(x), np.mean(y)
    return np.sum((x-xm)*(y-ym)) / (np.sqrt(np.sum((x-xm)**2)*np.sum((y-ym)**2))+eps)

def ssim(x,y):
    mu_x, mu_y = np.mean(x), np.mean(y)
    var_x, var_y = np.var(x), np.var(y)
    cov = np.mean((x-mu_x)*(y-mu_y))
    C1, C2 = 1e-4, 1e-4
    return ((2*mu_x*mu_y + C1)*(2*cov + C2)) / ((mu_x**2+mu_y**2+C1)*(var_x+var_y+C2))

def llr(x,y):
    return np.log((np.sum(x**2)+eps)/(np.sum(y**2)+eps))

def energy(x):
    return np.sum(x**2)

def power(x):
    return np.mean(x**2)

def psd(x):
    X = np.fft.fft(x)
    return np.mean(np.abs(X)**2)

def spectral_dist(x,y):
    X = np.abs(np.fft.fft(x))
    Y = np.abs(np.fft.fft(y))
    return np.mean((X-Y)**2)

def nscr(x,y):
    return np.sum(x!=y)/len(x)*100

def uaci(x,y):
    return np.mean(np.abs(x-y))/(2 + eps)*100   # range is [-1,1] → max diff = 2

# ===============================
# APPROXIMATE ENTROPY
# ===============================
def ApEn(U, m=2, r=None):
    if r is None:
        r = 0.2*np.std(U)
    N = len(U)

    def phi(m):
        C = []
        for i in range(N-m+1):
            pattern = U[i:i+m]
            count = 0
            for j in range(N-m+1):
                if np.max(np.abs(pattern - U[j:j+m])) <= r:
                    count += 1
            C.append(count/(N-m+1))
        return np.sum(np.log(np.array(C)+eps))/(N-m+1)

    return phi(m) - phi(m+1)

# ===============================
# SEGMENTAL SNR
# ===============================
def segmental_snr(x,y,frame=1024):
    N = len(x)
    frames = N//frame
    vals = []
    for i in range(frames):
        xs = x[i*frame:(i+1)*frame]
        ys = y[i*frame:(i+1)*frame]
        val = 10*np.log10((np.sum(xs**2)+eps)/(np.sum((xs-ys)**2)+eps))
        vals.append(val)
    vals = np.array(vals)
    return np.mean(vals), np.std(vals)

# ===============================
# KEY SENSITIVITY (SIMULATED)
# ===============================
np.random.seed(0)
enc2 = enc_n + np.random.uniform(-0.01, 0.01, len(enc_n))

def key_sensitivity(x,y):
    return np.sum(x!=y)/len(x)*100
# ===============================
# AUTOCORRELATION
# ===============================
def autocorr(x, p):
    r = np.zeros(p+1)
    for k in range(p+1):
        r[k] = np.sum(x[:len(x)-k] * x[k:])
    return r

# ===============================
# LEVINSON-DURBIN (LPC)
# ===============================
def levinson_durbin(r, p):
    a = np.zeros(p+1)
    e = r[0]

    a[0] = 1.0

    for i in range(1, p+1):
        acc = 0
        for j in range(1, i):
            acc += a[j] * r[i-j]

        k = -(r[i] + acc) / (e + eps)

        a_new = a.copy()
        for j in range(1, i):
            a_new[j] = a[j] + k * a[i-j]

        a_new[i] = k
        a = a_new

        e = e * (1 - k*k)

    return a

# ===============================
# LPC COEFF
# ===============================
def lpc_coeff(x, p=12):
    r = autocorr(x, p)
    return levinson_durbin(r, p)

# ===============================
# LPC-BASED LLR (FRAME-BASED)
# ===============================
def lpc_llr(x, y, p=12, frame=1024):
    N = len(x)
    frames = N // frame
    llr_vals = []

    for i in range(frames):
        xs = x[i*frame:(i+1)*frame]
        ys = y[i*frame:(i+1)*frame]

        if np.all(xs == 0) or np.all(ys == 0):
            continue

        ax = lpc_coeff(xs, p)
        ay = lpc_coeff(ys, p)

        Rx = autocorr(xs, p)

        # Toeplitz matrix
        R = np.zeros((p+1, p+1))
        for m in range(p+1):
            for n in range(p+1):
                R[m,n] = Rx[abs(m-n)]

        num = np.dot(ay, np.dot(R, ay))
        den = np.dot(ax, np.dot(R, ax))

        val = np.log((num + eps) / (den + eps))
        llr_vals.append(val)

    llr_vals = np.array(llr_vals)

    return np.mean(llr_vals), np.std(llr_vals)
# ===============================
# RESULTS
# ===============================
print("\n===== [-1,1] NORMALIZED RESULTS =====")

print("\n===== SNR =====")
print("Orig-Enc:", snr(orig_n,enc_n))
print("Orig-Dec:", snr(orig_n,dec_n))

print("\n===== ENTROPY =====")
print("Orig:", entropy(orig_n))
print("Enc :", entropy(enc_n))
print("Dec :", entropy(dec_n))

print("\n===== CORRELATION =====")
print("Orig-Enc:", correlation(orig_n,enc_n))
print("Orig-Dec:", correlation(orig_n,dec_n))

print("\n===== SSIM =====")
print("Orig-Enc:", ssim(orig_n,enc_n))
print("Orig-Dec:", ssim(orig_n,dec_n))

print("\n===== LLR =====")
print("Orig-Enc:", llr(orig_n,enc_n))
print("Orig-Dec:", llr(orig_n,dec_n))

print("\n===== ENERGY =====")
print("Orig:", energy(orig_n))
print("Enc :", energy(enc_n))
print("Dec :", energy(dec_n))

print("\n===== POWER =====")
print("Orig:", power(orig_n))
print("Enc :", power(enc_n))
print("Dec :", power(dec_n))

print("\n===== PSD =====")
print("Orig:", psd(orig_n))
print("Enc :", psd(enc_n))
print("Dec :", psd(dec_n))

print("\n===== SPECTRAL DIST =====")
print("Orig-Enc:", spectral_dist(orig_n,enc_n))
print("Orig-Dec:", spectral_dist(orig_n,dec_n))

print("\n===== NSCR & UACI =====")
print("NSCR OE:", nscr(orig_n,enc_n))
print("NSCR OD:", nscr(orig_n,dec_n))
print("UACI OE:", uaci(orig_n,enc_n))
print("UACI OD:", uaci(orig_n,dec_n))

print("\n===== SEGMENTAL SNR =====")
m1,s1 = segmental_snr(orig_n,enc_n)
m2,s2 = segmental_snr(orig_n,dec_n)
print("OE Mean:", m1, "Std:", s1)
print("OD Mean:", m2, "Std:", s2)

print("\n===== KEY SENSITIVITY =====")
print("Key Sensitivity:", key_sensitivity(enc_n,enc2))

print("\n===== LPC-BASED LLR =====")

m1, s1 = lpc_llr(orig_n, enc_n)
m2, s2 = lpc_llr(orig_n, dec_n)

print("Orig-Enc LLR Mean:", m1, "Std:", s1)
print("Orig-Dec LLR Mean:", m2, "Std:", s2)

print("\n===== APPROX ENTROPY =====")
print("Orig:", ApEn(orig_n))
print("Enc :", ApEn(enc_n))
print("Dec :", ApEn(dec_n))


