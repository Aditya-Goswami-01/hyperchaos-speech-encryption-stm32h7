/*
 * sbox.h
 *
 *  Created on: Mar 4, 2026
 *      Author: ProBook
 */

#ifndef INC_SBOX_H_
#define INC_SBOX_H_

#include <stdint.h>
#include "hyperchaos.h"

#define SBOX_SIZE 256

// Generate dynamic S-box using hyperchaotic PRNG
void generate_sbox(uint8_t sbox[256], HyperState *hc, uint32_t speech_seed);

// Generate inverse S-box
void generate_inverse_sbox(uint8_t inv[SBOX_SIZE], const uint8_t sbox[SBOX_SIZE]);


#endif /* INC_SBOX_H_ */
