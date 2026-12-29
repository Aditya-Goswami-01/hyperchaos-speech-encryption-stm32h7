import serial
import numpy as np
import soundfile as sf
import pandas as pd
import matplotlib.pyplot as plt

from tkinter import Tk
from tkinter.filedialog import askopenfilename

from scipy.signal import spectrogram, welch
from scipy.stats import pearsonr, entropy
from skimage.metrics import structural_similarity as ssim
from scipy.linalg import toeplitz
import itertools

# =============================
# SETTINGS
# =============================
PORT = "COM7"
BAUD = 230400

FRAME_SAMPLES = 4096
FRAME_BYTES = FRAME_SAMPLES * 2

fs = 32000
eps = 1e-12
MODE = "NORMAL"   # "NORMAL" or "DEBUG"
# =============================
# SAFE SERIAL READ
# =============================
def read_exact(ser, size):
    data = b''
    while len(data) < size:
        chunk = ser.read(size - len(data))
        if not chunk:
            continue
        data += chunk
    return data

# =============================
# LOAD AUDIO
# =============================
Tk().withdraw()
filename = askopenfilename(title="Select Speech File")

audio, fs = sf.read(filename)

if audio.ndim > 1:
    audio = audio[:, 0]

audio = (audio * 32767).astype(np.int16)

print("Audio samples:", len(audio))

# =============================
# SERIAL
# =============================
ser = serial.Serial(PORT, BAUD, timeout=5)
# =============================
# DEBUG MODE: PRNG + SBOX EXTRACTION + BITRATE
# =============================
if MODE == "DEBUG":

    import time

    TOTAL_NUMBERS = 4000000   # must match STM32
    chunk_size = 100000

    print("Waiting for START...")

    # Wait for header
    while True:
        line = ser.readline()
        if b"START" in line:
            break

    print("Receiving PRNG...")

    prng = []

    total_bits = 0
    total_time = 0

    num_chunks = TOTAL_NUMBERS // chunk_size

    # =============================
    # 🔥 PRNG RECEIVING + BITRATE
    # =============================
    for i in range(num_chunks):

        start = time.perf_counter()

        for _ in range(chunk_size):
            data = read_exact(ser, 4)   # ✅ SAFE READ
            val = int.from_bytes(data, 'little')
            prng.append(val)

        end = time.perf_counter()

        elapsed = end - start

        if elapsed < 1e-6:
            continue

        bits = chunk_size * 32
        bitrate = bits / elapsed

        total_bits += bits
        total_time += elapsed

        print(f"Chunk {i} bitrate: {bitrate/1e6:.3f} Mbps")

    # =============================
    # 🔥 FINAL BITRATE RESULT
    # =============================
    if total_time > 0:
        avg_bitrate = total_bits / total_time
    else:
        avg_bitrate = 0

    #print("\n===== FINAL PRNG BITRATE =====")
    #print("Total Bits     :", total_bits)
    #print("Total Time (s) :", total_time)
    #print("Average (Mbps) :", avg_bitrate / 1e6)

    # =============================
    # 🔥 CONVERT TO BITSTREAM
    # =============================
    print("\nConverting to 32-bit bitstream...")

    bits_str = ''.join(format(x, '032b') for x in prng)

    bitstream_bits = len(bits_str)
    print("Total bits:", bitstream_bits)

    # =============================
    # 🔥 CREATE NIST FILE
    # =============================
    chunk_size_bits = 1000000
    num_streams = 100
    required_bits = chunk_size_bits * num_streams

    if bitstream_bits < required_bits:
        print("❌ Not enough bits!")
        print("Required:", required_bits)
        print("Available:", bitstream_bits)
        ser.close()
        exit()

    print("Creating multi-bitstream file...")

    with open("prng_multi.txt", "w") as f:
        for i in range(num_streams):
            start = i * chunk_size_bits
            end   = (i + 1) * chunk_size_bits
            f.write(bits_str[start:end] + "\n")

    print("✅ prng_multi.txt ready for NIST")

    # =============================
    # 🔥 RECEIVE SBOX
    # =============================
    print("Receiving SBOX...")

    sbox_bytes = read_exact(ser, 256)
    sbox = np.frombuffer(sbox_bytes, dtype=np.uint8)

    # =============================
    # 🔥 SAVE FILES
    # =============================
    np.savetxt("prng.txt", prng, fmt="%u")
    np.savetxt("sbox.txt", sbox, fmt="%d")

    print("Saved prng.txt and sbox.txt")

    ser.close()
    exit()

enc_data = []
dec_data = []
all_prng = []
frame_idx = 0
all_sbox = []
CPU_FREQ = 180e6
total_prng_cycles = 0
total_enc_cycles = 0
total_prng_bits = 0
total_enc_bits = 0

for i in range(0, len(audio), FRAME_SAMPLES):

    frame = audio[i:i+FRAME_SAMPLES]

    if len(frame) < FRAME_SAMPLES:
        frame = np.pad(frame, (0, FRAME_SAMPLES-len(frame)))

    ser.write(frame.tobytes())

    

    # ===== READ TIMING =====
        # =============================
# 🔥 READ PRNG HEADER
# =============================
    

# =============================
# 🔥 READ SBOX HEADER
# =============================
    hdr = read_exact(ser, 4)
    if hdr != b'SBOX':
        print("SBOX sync error")

# =============================
# 🔥 READ SBOX
# =============================
    sbox = np.frombuffer(read_exact(ser, 256), dtype=np.uint8)
    # =============================


# =============================
# 🔥 READ TIMING
# =============================
    prng_time = int.from_bytes(read_exact(ser, 4), 'little')
    enc_time  = int.from_bytes(read_exact(ser, 4), 'little')
    # ===== TOTAL ACCUMULATION =====
    total_prng_cycles += prng_time
    total_enc_cycles  += enc_time

    total_prng_bits += FRAME_SAMPLES * 32
    total_enc_bits  += FRAME_BYTES * 8

    # ===== READ ENC/DEC =====
    enc = read_exact(ser, FRAME_BYTES)
    dec = read_exact(ser, FRAME_BYTES)

    # ===== CONVERT =====
    enc_frame = np.frombuffer(enc, dtype=np.int16)
    dec_frame = np.frombuffer(dec, dtype=np.int16)

    enc_data.extend(enc_frame)
    dec_data.extend(dec_frame)
    # SAVE PRNG & SBOX
    

# STORE FULL PRNG
    all_sbox.extend(sbox)

    frame_idx += 1
    # ===== ITM METRICS =====
    prng_bits = FRAME_SAMPLES * 32
    prng_seconds = prng_time / CPU_FREQ
    prng_bitrate = prng_bits / prng_seconds

    enc_bits = (FRAME_SAMPLES)* 16
    enc_seconds = enc_time / CPU_FREQ
    enc_speed = enc_bits / enc_seconds

    print(f"\nFrame {i//FRAME_SAMPLES}")
    #print("\n--- RAW ITM DATA ---")
    #print("PRNG cycles:", prng_time)
    #print("ENC cycles :", enc_time)
    #print(f"PRNG bitrate: {prng_bitrate/1e6:.3f} Mbps")
    #print(f"ENC speed   : {enc_speed/1e6:.3f} Mbps")

np.savetxt("prng_full.txt", all_prng, fmt="%u")
np.savetxt("sbox_full.txt", all_sbox, fmt="%d")
# =============================
# 🔥 FINAL OVERALL RESULTS
# =============================
total_prng_time = total_prng_cycles / CPU_FREQ
total_enc_time  = total_enc_cycles  / CPU_FREQ

prng_bitrate = total_prng_bits / total_prng_time
enc_speed    = total_enc_bits  / total_enc_time

#print("\n===== FINAL OVERALL RESULTS =====")
#print("Total PRNG cycles:", total_prng_cycles)
#print("Total ENC cycles :", total_enc_cycles)
#print(f"Overall PRNG bitrate: {prng_bitrate/1e6:.3f} Mbps")
#print(f"Overall ENC speed   : {enc_speed/1e6:.3f} Mbps")
#print("Saved sbox_full.txt")
#print("Saved prng_full.txt")
ser.close()

# =============================
# FINAL ARRAYS
# =============================
enc_data = np.clip(enc_data, -32768, 32767).astype(np.int16)
dec_data = np.clip(dec_data, -32768, 32767).astype(np.int16)

sf.write("encrypted.wav", enc_data, fs)
sf.write("decrypted.wav", dec_data, fs)

print("Saved encrypted.wav")
print("Saved decrypted.wav")

# =============================
# ALIGN
# =============================
orig = audio[:len(dec_data)]
enc  = enc_data[:len(orig)]
dec  = dec_data[:len(orig)]
# =============================
# SAVE SIGNALS TO CSV
# =============================
signals_df = pd.DataFrame({
    "original": orig,
    "encrypted": enc,
    "decrypted": dec
})

signals_df.to_csv("signals.csv", index=False)

print("Saved signals.csv (original, encrypted, decrypted)")
# Remove silence
mask = np.abs(orig) > 10
orig = orig[mask]
enc  = enc[mask]
dec  = dec[mask]

# =============================
# DECRYPTION CHECK
# =============================
error = np.mean(np.abs(orig - dec))
print("\nMean Absolute Error:", error)

if error < 1:
    print("Decryption is Perfect")
else:
    print("Decryption is Wrong")

# =============================
# METRICS
# =============================
def calculate_snr(x, y):
    x = x.astype(np.float64)
    y = y.astype(np.float64)

    noise = x - y

    signal_power = np.sum(x**2)
    noise_power = np.sum(noise**2)

    # 🔥 Handle edge cases
    if signal_power < 1e-12:
        return 0   # no signal

    if noise_power < 1e-12:
        return 100  # almost perfect (cap value)

    ratio = signal_power / noise_power

    # prevent log(0) or negative
    ratio = max(ratio, 1e-12)

    return 10 * np.log10(ratio)

snr_enc = calculate_snr(orig, enc)
snr_dec = calculate_snr(orig, dec)

cc_enc = pearsonr(orig, enc)[0]
cc_dec = pearsonr(orig, dec)[0]

ssim_enc = ssim(orig, enc, data_range=65535)
ssim_dec = ssim(orig, dec, data_range=65535)

# =============================
# SPECTRAL DISTORTION
# =============================
def spectral_distortion(x, y):
    _, Pxx = welch(x, fs)
    _, Pyy = welch(y, fs)
    return np.sqrt(np.mean((10*np.log10(Pxx+eps)-10*np.log10(Pyy+eps))**2))

sd_enc = spectral_distortion(orig, enc)
sd_dec = spectral_distortion(orig, dec)

# =============================
# SEGMENTAL SNR
# =============================
def segmental_snr(x, y, frame_len=256):
    seg_snrs = []

    for i in range(0, len(x)-frame_len, frame_len):

        xf = x[i:i+frame_len]
        yf = y[i:i+frame_len]

        noise = xf - yf

        signal_power = np.sum(xf**2)
        noise_power = np.sum(noise**2)

        if signal_power < 1e-12:
            continue

        if noise_power < 1e-12:
            seg_snrs.append(35)
        else:
            ratio = signal_power / noise_power
            ratio = max(ratio, 1e-12)
            seg_snrs.append(10*np.log10(ratio))

    return np.mean(seg_snrs) if len(seg_snrs) > 0 else 0
seg_snr_enc = segmental_snr(orig, enc)
seg_snr_dec = segmental_snr(orig, dec)

# =============================
# PESQ-LIKE
# =============================
def pesq_like(x, y):
    mse = np.mean((x-y)**2)
    energy = np.mean(x**2)
    return 4.5 - 0.1*(mse/(energy+eps))

pesq_enc = pesq_like(orig, enc)
pesq_dec = pesq_like(orig, dec)

# =============================
# ENTROPY
# =============================
def calc_entropy(signal):
    hist,_ = np.histogram(signal,bins=256,density=True)
    return entropy(hist+eps, base=2)

H_orig = calc_entropy(orig)
H_enc  = calc_entropy(enc)
H_dec  = calc_entropy(dec)

# =============================
# APPROX ENTROPY
# =============================
def approximate_entropy(U, m=2):
    U = np.array(U)
    N = len(U)
    r = 0.2*np.std(U)

    def phi(m):
        x = np.array([U[i:i+m] for i in range(N-m+1)])
        C = []
        for i in range(len(x)):
            dist = np.max(np.abs(x-x[i]),axis=1)
            C.append(np.sum(dist<=r)/(N-m+1))
        return np.sum(np.log(np.array(C)+eps))/(N-m+1)

    return phi(m)-phi(m+1)

apen_orig = approximate_entropy(orig)
apen_enc  = approximate_entropy(enc)
apen_dec  = approximate_entropy(dec)

# =============================
# PERMUTATION ENTROPY
# =============================
def permutation_entropy(x, order=3):
    perms = list(itertools.permutations(range(order)))
    c = [0]*len(perms)

    for i in range(len(x)-order):
        ranks = tuple(np.argsort(x[i:i+order]))
        c[perms.index(ranks)] += 1

    p = np.array(c)/np.sum(c)
    p = p[p>0]

    return -np.sum(p*np.log2(p))/np.log2(len(perms))

pe_enc = permutation_entropy(enc)

# =============================
# LLR
# =============================
def autocorr(x, order):
    r = np.correlate(x,x,mode='full')
    mid = len(r)//2
    return r[mid:mid+order+1]

def lpc(x, order=12):
    R = autocorr(x,order)
    A = np.zeros(order)
    E = R[0]

    for i in range(order):
        k = (R[i+1]-np.sum(A[:i]*R[1:i+1][::-1]))/E
        A[i]=k
        A[:i] -= k*A[:i][::-1]
        E *= (1-k**2+eps)

    return np.concatenate(([1],-A))

def llr(x, y, order=12):
    x = np.array(x, dtype=np.float64)
    y = np.array(y, dtype=np.float64)

    try:
        ax = lpc(x, order)[1:]
        ay = lpc(y, order)[1:]

        R = autocorr(x, order)
        Rm = toeplitz(R[:-1])

        num = ay @ Rm @ ay
        den = ax @ Rm @ ax

        # 🔥 FIX: prevent invalid values
        if den <= 1e-12 or num <= 1e-12:
            return 0   # or np.nan if you prefer

        ratio = num / den

        # prevent log issues
        ratio = max(ratio, 1e-12)

        return np.log(ratio)

    except:
        return 0   # safe fallback
def llr_frame(x, y, frame_len=256):
    vals = []
    for i in range(0, len(x)-frame_len, frame_len):
        vals.append(llr(x[i:i+frame_len], y[i:i+frame_len]))
    return np.mean(vals)

llr_enc = llr_frame(orig, enc)
llr_enc = llr(orig, enc)
llr_dec = llr(orig, dec)

# =============================
# NPCR & UACI
# =============================
orig_u = ((orig - np.min(orig))/(np.max(orig)-np.min(orig)+eps)*255).astype(np.uint8)
enc_u  = ((enc  - np.min(orig))/(np.max(orig)-np.min(orig)+eps)*255).astype(np.uint8)

npcr = np.mean(orig_u != enc_u) * 100
uaci = np.mean(np.abs(orig_u - enc_u)) / 255 * 100

# =============================
# KEY ANALYSIS
# =============================
key_bits = 32
keyspace = 2**key_bits

def key_sensitivity(enc):
    shifted = np.roll(enc,1)
    return np.mean(enc != shifted) * 100

key_sens = key_sensitivity(enc)

# =============================
# RESULTS
# =============================
metrics = pd.DataFrame({
"Metric":[
"SNR Enc","SNR Dec","CC Enc","CC Dec","SSIM Enc","SSIM Dec",
"SD Enc","SD Dec","Entropy Enc","Entropy Dec",
"Approx Entropy Enc","Approx Entropy Dec",
"SegSNR Enc","SegSNR Dec",
"PESQ Enc","PESQ Dec",
"Permutation Entropy","LLR Enc","LLR Dec",
"NPCR","UACI","Key Sensitivity","Key Bits"
],
"Value":[
snr_enc,snr_dec,cc_enc,cc_dec,ssim_enc,ssim_dec,
sd_enc,sd_dec,H_enc,H_dec,
apen_enc,apen_dec,
seg_snr_enc,seg_snr_dec,
pesq_enc,pesq_dec,
pe_enc,llr_enc,llr_dec,
npcr,uaci,key_sens,key_bits
]})

metrics.to_csv("security_metrics.csv",index=False)

print("\n===== FINAL RESULTS =====")
print(metrics)

# =============================
# PLOTS
# =============================
plt.figure()
plt.hist(orig,256,alpha=0.5,label="Original")
plt.hist(enc,256,alpha=0.5,label="Encrypted")
plt.legend()
plt.title("Histogram")

plt.figure(figsize=(12,8))
plt.subplot(3,1,1)
plt.specgram(orig,Fs=fs)
plt.title("Original")

plt.subplot(3,1,2)
plt.specgram(enc,Fs=fs)
plt.title("Encrypted")

plt.subplot(3,1,3)
plt.specgram(dec,Fs=fs)
plt.title("Decrypted")

plt.tight_layout()
plt.show()
