#include "hyperchaos.h"
#include <math.h>
#include <string.h>

// parameters
#define A_CONST 10.0f
#define B_CONST (8.0f/3.0f)
#define C_CONST 28.0f
#define D_CONST 1.12f
#define K_CONST 7.3f
#define H_CONST -1.0f
#define L_CONST -1.0f

#define DT 0.001f

static void system(float X[6], float dX[6])
{
    float x=X[0], y=X[1], z=X[2];
    float u=X[3], v=X[4], w=X[5];

    dX[0]=A_CONST*(y-x)+u+sinf(v);
    dX[1]=C_CONST*x-y-x*z+v+cosf(w);
    dX[2]=-B_CONST*z+x*y+tanhf(x);
    dX[3]=D_CONST*u-x*z+y*z;
    dX[4]=-K_CONST*y+x*w+sinf(z);
    dX[5]=H_CONST*w+L_CONST*y+cosf(x*y);
}

static void rk4(float X[6])
{
    float k1[6],k2[6],k3[6],k4[6],Xt[6];

    system(X,k1);

    for(int i=0;i<6;i++) Xt[i]=X[i]+0.5f*DT*k1[i];
    system(Xt,k2);

    for(int i=0;i<6;i++) Xt[i]=X[i]+0.5f*DT*k2[i];
    system(Xt,k3);

    for(int i=0;i<6;i++) Xt[i]=X[i]+DT*k3[i];
    system(Xt,k4);

    for(int i=0;i<6;i++)
        X[i]+=DT*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6.0f;
}

void hyperchaos_init(HyperState *s)
{
    float X[6]={0.11f,0.27f,0.33f,0.19f,0.23f,0.29f};

    for(int i=0;i<10000;i++) rk4(X);

    memcpy(s, X, sizeof(float)*6);

}

uint32_t hyperchaos_prng32(HyperState *s)
{
    float X[6] = {s->x, s->y, s->z, s->u, s->v, s->w};

    // ONE RK4 PER OUTPUT
    rk4(X);

    // update state
    s->x = X[0];
    s->y = X[1];
    s->z = X[2];
    s->u = X[3];
    s->v = X[4];
    s->w = X[5];

    // generate ONE 32-bit value
    uint32_t a = (uint32_t)(fabsf(s->x) * 1e6f);
    uint32_t b = (uint32_t)(fabsf(s->y) * 1e6f);
    uint32_t c = (uint32_t)(fabsf(s->z) * 1e6f);
    uint32_t d = (uint32_t)(fabsf(s->u) * 1e6f);

    uint32_t r = a ^ (b << 7) ^ (c >> 3) ^ (d << 11);

    // whitening
    r ^= r << 13;
    r ^= r >> 17;
    r ^= r << 5;
    r ^= r >> 9;

    return r;
}
