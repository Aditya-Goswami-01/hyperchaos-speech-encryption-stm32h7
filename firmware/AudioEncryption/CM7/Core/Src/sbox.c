#include "sbox.h"
#include <stdint.h>
#include <limits.h>

void generate_sbox(uint8_t sbox[256], HyperState *hc, uint32_t speech_seed)
{
    for(int i=0;i<256;i++) sbox[i]=i;

    for(int i=255;i>0;i--)
    {
    	uint32_t r = hyperchaos_prng32(hc);
    	r ^= (speech_seed + (i << 8));
        int j = r % (i+1);

        uint8_t t = sbox[i];
        sbox[i]=sbox[j];
        sbox[j]=t;
    }
}

void generate_inverse_sbox(uint8_t inv[256], const uint8_t sbox[256])
{
    for(int i=0;i<256;i++)
        inv[sbox[i]] = i;
}
