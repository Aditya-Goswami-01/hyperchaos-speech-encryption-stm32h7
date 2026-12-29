/*
 * hyperchaos.h
 *
 *  Created on: Mar 4, 2026
 *      Author: ProBook
 */

#ifndef INC_HYPERCHAOS_H_
#define INC_HYPERCHAOS_H_

#include <stdint.h>

// ===============================
// Hyperchaotic State (4D system)
// ===============================
typedef struct
{
    float x;
    float y;
    float z;
    float u;
    float v;
    float w;
} HyperState;





// ===============================
// Initialize state
// ===============================
void hyperchaos_init(HyperState *s);


// ===============================
// Generate 32-bit PRNG output
// ===============================
uint32_t hyperchaos_prng32(HyperState *s);

#endif /* INC_HYPERCHAOS_H_ */
