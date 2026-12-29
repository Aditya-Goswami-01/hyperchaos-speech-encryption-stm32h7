import numpy as np
import pandas as pd

# ===============================
# LOAD SBOX STREAM
# ===============================
def load_sbox_stream(file_path):
    with open(file_path, 'r') as f:
        data = [int(x.strip()) for x in f.readlines() if x.strip().isdigit()]
    return np.array(data)

# ===============================
# EXTRACT FRAMES (256 values)
# ===============================
def extract_frames(data, frame_size=256, num_frames=3):
    frames = []
    for i in range(num_frames):
        frame = data[i*frame_size:(i+1)*frame_size]
        if len(frame) == frame_size:
            frames.append(np.array(frame))
    return frames

# ===============================
# SAVE 16x16 SBOX
# ===============================
def save_sboxes(frames):
    for i, frame in enumerate(frames):
        mat = frame.reshape(16,16)
        pd.DataFrame(mat).to_csv(f"sbox_frame_{i+1}.csv", index=False)

# ===============================
# BOOLEAN FUNCTION
# ===============================
def get_boolean_function(sbox, bit):
    return np.array([(val >> bit) & 1 for val in sbox])

# ===============================
# WALSH TRANSFORM
# ===============================
def walsh_transform(f):
    n = len(f)
    W = np.copy(f)*2 - 1
    h = 1
    while h < n:
        for i in range(0, n, h*2):
            for j in range(i, i+h):
                x = W[j]
                y = W[j+h]
                W[j] = x + y
                W[j+h] = x - y
        h *= 2
    return W

# ===============================
# NONLINEARITY
# ===============================
def nonlinearity(f):
    W = walsh_transform(f)
    return 128 - (np.max(np.abs(W)) // 2)

# ===============================
# SAC MATRIX (8x8)
# ===============================
def compute_sac(sbox):
    n = 8
    sac = np.zeros((n,n))

    for i in range(n):      # input bit
        for j in range(n):  # output bit
            count = 0
            for x in range(256):
                y1 = sbox[x]
                y2 = sbox[x ^ (1 << i)]
                bit_diff = ((y1 >> j) & 1) ^ ((y2 >> j) & 1)
                count += bit_diff

            sac[i][j] = count / 256.0

    return sac

# ===============================
# DYNAMIC DISTANCE MATRIX (8x8) ✔ INTEGER
# ===============================
def dynamic_distance_matrix(sbox):
    n = 8
    dd = np.zeros((n,n))

    for i in range(n):
        for j in range(n):
            total = 0
            for x in range(256):
                y1 = sbox[x]
                y2 = sbox[x ^ (1 << i)]

                # Only j-th output bit difference
                bit_diff = ((y1 >> j) & 1) ^ ((y2 >> j) & 1)
                total += bit_diff

            dd[i][j] = round((total/256) *8)    # ✔ INTEGER (NO DIVISION)

    return dd

# ===============================
# BIC NONLINEARITY MATRIX (8x8)
# ===============================
def bic_nl_matrix(sbox):
    n = 8
    matrix = np.zeros((n,n))

    for i in range(n):
        for j in range(n):
            f1 = get_boolean_function(sbox, i)
            f2 = get_boolean_function(sbox, j)

            combined = f1 ^ f2
            matrix[i][j] = nonlinearity(combined)

    return matrix

# ===============================
# BIJECTIVITY
# ===============================
def is_bijective(sbox):
    return len(np.unique(sbox)) == 256

# ===============================
# MAIN PROCESS
# ===============================
def process_sbox(file_path):

    data = load_sbox_stream(file_path)
    frames = extract_frames(data)

    save_sboxes(frames)

    summary = []

    for idx, sbox in enumerate(frames):

        # --- Nonlinearity ---
        nl_values = [nonlinearity(get_boolean_function(sbox, b)) for b in range(8)]

        # --- SAC ---
        sac = compute_sac(sbox)

        # --- Dynamic Distance ---
        dd = dynamic_distance_matrix(sbox)

        # --- BIC NL ---
        bic_matrix = bic_nl_matrix(sbox)
        bic_values = bic_matrix[np.triu_indices(8,1)]

        # --- Bijective ---
        bij = is_bijective(sbox)

        # SAVE MATRICES
        pd.DataFrame(sac).to_csv(f"SAC_matrix_frame_{idx+1}.csv", index=False)
        pd.DataFrame(dd).to_csv(f"DD_matrix_frame_{idx+1}.csv", index=False)
        pd.DataFrame(bic_matrix).to_csv(f"BIC_NL_matrix_frame_{idx+1}.csv", index=False)

        # SUMMARY
        summary.append({
            "Frame": idx+1,

            "NL_min": np.min(nl_values),
            "NL_max": np.max(nl_values),
            "NL_mean": np.mean(nl_values),

            "SAC_min": np.min(sac),
            "SAC_max": np.max(sac),
            "SAC_mean": np.mean(sac),

            "DD_min": np.min(dd),
            "DD_max": np.max(dd),
            "DD_mean": np.mean(dd),

            "BIC_NL_min": np.min(bic_values),
            "BIC_NL_max": np.max(bic_values),
            "BIC_NL_mean": np.mean(bic_values),

            "Bijective": bij
        })

    pd.DataFrame(summary).to_csv("SBOX_final_summary.csv", index=False)

    print("✅ All files generated successfully!")

# ===============================
# RUN
# ===============================
process_sbox("sbox_full.txt")
