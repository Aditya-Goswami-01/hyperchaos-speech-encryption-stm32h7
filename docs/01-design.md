# Design

## 6D hyperchaotic system

    dx/dt = a(y - x) + u + sin(v)
    dy/dt = cx - y - xz + v + cos(w)
    dz/dt = -bz + xy + tanh(x)
    du/dt = du - xz + yz
    dv/dt = -ky + xw + sin(z)
    dw/dt = hw + ly + cos(xy)

Parameters: a=10, b=8/3, c=28, d=1.12, k=7.3, h=-1, l=-1.
Initial state: (0.11, 0.27, 0.33, 0.19, 0.23, 0.29). Step size: 0.001.

Lyapunov exponents (RK4, T=100): 0.7233, 0.0292, -0.2540, -0.8909, -1.6945, -11.4598. Two are positive and the sum is negative (about -13.55), so the system is hyperchaotic and dissipative.

![Attractors](../assets/attractors.png)

## PRNG

The firmware discards 10,000 warm-up steps. Each output then takes one RK4 step, scales |x|, |y|, |z|, |u| to integers, combines them with shifts and XOR, and applies an XOR-shift whitening stage.

![PRNG plots](../assets/prng.png)

## Dynamic S-box

For every frame, the seed is the XOR of all samples, each shifted by (index mod 8). A 0 to 255 table is shuffled with Fisher-Yates using PRNG output XOR (seed + (i << 8)). The shuffle keeps the table bijective, so an inverse S-box exists.

## Encryption

For sample i:

1. r = PRNG XOR (i * 0x9E3779B9) XOR seed
2. k = 16-bit key from r (XOR-shift, then fold)
3. P = P XOR (k XOR (k >> 3))
4. Substitute each byte: S[low XOR k_low], S[high XOR k_high]
5. P = P XOR ((k << 5) | (k >> 3))

Then, across the frame: C[i] = P[i] XOR (C[i-1] >> 3) XOR (C[i-1] << 5).

Decryption applies the inverse steps in reverse order, starting from the same PRNG state and seed.

## UART protocol (230400 baud)

![Protocol](../assets/protocol.png)

| Direction | Contents | Bytes |
|---|---|---|
| PC to STM32 | raw 16-bit PCM frame | 8192 |
| STM32 to PC | "SBOX" header | 4 |
| | S-box | 256 |
| | PRNG cycles, encryption cycles | 4 + 4 |
| | encrypted frame | 8192 |
| | decrypted frame (for verification) | 8192 |

Total reply: 16,652 bytes.
