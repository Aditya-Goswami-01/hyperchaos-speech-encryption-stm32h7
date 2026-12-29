/*
 * fixed_point.h
 *
 *  Created on: Mar 4, 2026
 *      Author: ProBook
 */

#ifndef INC_FIXED_POINT_H_
#define INC_FIXED_POINT_H_

#include <stdint.h>
#include <math.h>
typedef int32_t q31;

#define Q31_SHIFT 24
#define FLOAT_TO_Q31(x) ((q31)((x) * (1<<Q31_SHIFT)))

static inline q31 q31_mul(q31 a,q31 b)
{
    return (q31)(((int64_t)a*b)>>Q31_SHIFT);
}

static inline q31 q31_sin(q31 x)
{
    float fx = (float)x / (1<<Q31_SHIFT);
    return FLOAT_TO_Q31(sinf(fx));
}

static inline q31 q31_cos(q31 x)
{
    float fx = (float)x / (1<<Q31_SHIFT);
    return FLOAT_TO_Q31(cosf(fx));
}

static inline q31 q31_tanh(q31 x)
{
    float fx = (float)x / (1<<Q31_SHIFT);
    return FLOAT_TO_Q31(tanhf(fx));
}
#endif /* INC_FIXED_POINT_H_ */
