#include "crypto.h"
#include <string.h>
#include "stm32h7xx.h"

// ===============================
// KEY GENERATION (16-bit from 32-bit PRNG)
// ===============================
static uint16_t generate_key16(uint32_t r)
{
    r ^= r << 13;
    r ^= r >> 17;
    r ^= r << 5;
    r ^= r >> 9;

    return (uint16_t)(r ^ (r >> 16));
}

// ===============================
// ENCRYPTION
// ===============================
void encrypt_frame(int16_t *out,
                   int16_t *in,
                   int len,
                   uint8_t *sbox,
                   HyperState *hc,
                   uint32_t *prng_time,
                   uint32_t *enc_time,
                   uint32_t speech_seed)
{
    uint32_t enc_cycles  = 0;
    uint32_t prng_cycles = 0;
    uint32_t enc_start = DWT->CYCCNT;
    uint32_t t_start = DWT->CYCCNT;

    for(int i = 0; i < len; i++)
    {
    	uint32_t t1 = DWT->CYCCNT;
    	uint32_t r_raw = hyperchaos_prng32(hc);
    	uint32_t t2 = DWT->CYCCNT;

    	prng_cycles += (t2 - t1);

        uint16_t x = (uint16_t)in[i];

        uint32_t r = r_raw ^ (i * 0x9E3779B9) ^ speech_seed;
        uint16_t k = generate_key16(r);

        x ^= (k ^ (k >> 3));

        uint8_t lo = x & 0xFF;
        uint8_t hi = (x >> 8) & 0xFF;

        lo = sbox[lo ^ (k & 0xFF)];
        hi = sbox[hi ^ ((k >> 8) & 0xFF)];

        x = (hi << 8) | lo;

        x ^= (uint16_t)((k << 5) | (k >> 3));

        out[i] = (int16_t)x;
    }

    // FINAL DIFFUSION
    uint16_t prev = out[0];
    for(int i = 1; i < len; i++)
    {
        uint16_t temp = out[i] ^ (prev >> 3) ^ (prev << 5);
        prev = temp;
        out[i] = temp;
    }

    uint32_t enc_end = DWT->CYCCNT;

    *prng_time = prng_cycles;
    *enc_time  = enc_end - enc_start;
}
// ===============================
// DECRYPTION
// ===============================
void decrypt_frame(int16_t *out,
                   int16_t *in,
                   int len,
                   uint8_t *inv_sbox,
                   HyperState *hc, uint32_t speech_seed)
{
    // ===== REVERSE FINAL DIFFUSION =====
    uint16_t prev = in[0];
    for(int i = 1; i < len; i++)
    {
        uint16_t curr = in[i];
        uint16_t orig = curr ^ (prev >> 3) ^ (prev << 5);
        in[i] = orig;
        prev = curr;
    }

    for(int i = 0; i < len; i++)
    {
        uint16_t x = (uint16_t)in[i];

        // ===== SAME PRNG =====
        uint32_t r = hyperchaos_prng32(hc) ^ (i * 0x9E3779B9) ^ speech_seed;
        uint16_t k = generate_key16(r);

        // ===== REVERSE MIXING =====
        x ^= (uint16_t)((k << 5) | (k >> 3));

        // ===== SPLIT =====
        uint8_t lo = x & 0xFF;
        uint8_t hi = (x >> 8) & 0xFF;

        // ===== REVERSE CONFUSION =====
        lo = inv_sbox[lo] ^ (k & 0xFF);
        hi = inv_sbox[hi] ^ ((k >> 8) & 0xFF);

        x = (hi << 8) | lo;

        // ===== REVERSE DIFFUSION =====
        x ^= (k ^ (k >> 3));

        out[i] = (int16_t)x;
    }
}
