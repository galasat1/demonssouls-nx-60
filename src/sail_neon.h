/* sail_neon.h -- 4:2:0 (planar) BT.709 limited range -> RGBA/ARGB, 16 pixels at a time; the same numbers as convert() in
 * sail_movie.cpp: (298 (Y-16) + 459 V' + 128) >> 8 and so on, clamped (vqrshrun rounds by 128 and saturates). Me 26/12/2026. */
#pragma once
#include <arm_neon.h>
#include <stddef.h>
#include <stdint.h>

static inline void sail_neon_row(const uint8_t* y, const uint8_t* u, const uint8_t* v, uint8_t* o, int w, int rgba)
{
    const int16x8_t c16 = vdupq_n_s16(16), c128 = vdupq_n_s16(128);
    const uint8x16_t full = vdupq_n_u8(255);
    for (int c = 0; c + 16 <= w; c += 16, y += 16, u += 8, v += 8, o += 64) {
        const uint8x16_t yy = vld1q_u8(y);
        const int16x8_t yl = vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(vget_low_u8(yy))), c16);
        const int16x8_t yh = vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(vget_high_u8(yy))), c16);
        const int16x8_t us = vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(vld1_u8(u))), c128);
        const int16x8_t vs = vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(vld1_u8(v))), c128);
        uint8x16_t out[3];
        const int16x8_t ys[2] = {yl, yh};
        const int16x8_t ud[2] = {vzip1q_s16(us, us), vzip2q_s16(us, us)}, vd[2] = {vzip1q_s16(vs, vs), vzip2q_s16(vs, vs)};
        uint8x8_t part[3][2];
        for (int h = 0; h < 2; h++) {
            const int32x4_t a = vmull_n_s16(vget_low_s16(ys[h]), 298), b = vmull_n_s16(vget_high_s16(ys[h]), 298);
            const int16x4_t u0 = vget_low_s16(ud[h]), u1 = vget_high_s16(ud[h]), v0 = vget_low_s16(vd[h]), v1 = vget_high_s16(vd[h]);
            part[0][h] = vqmovn_u16(vcombine_u16(vqrshrun_n_s32(vmlal_n_s16(a, v0, 459), 8), vqrshrun_n_s32(vmlal_n_s16(b, v1, 459), 8)));
            part[1][h] = vqmovn_u16(vcombine_u16(vqrshrun_n_s32(vmlsl_n_s16(vmlsl_n_s16(a, u0, 55), v0, 136), 8),
                                                 vqrshrun_n_s32(vmlsl_n_s16(vmlsl_n_s16(b, u1, 55), v1, 136), 8)));
            part[2][h] = vqmovn_u16(vcombine_u16(vqrshrun_n_s32(vmlal_n_s16(a, u0, 541), 8), vqrshrun_n_s32(vmlal_n_s16(b, u1, 541), 8)));
        }
        for (int k = 0; k < 3; k++) out[k] = vcombine_u8(part[k][0], part[k][1]);
        const uint8x16x4_t px = rgba ? (uint8x16x4_t){{out[0], out[1], out[2], full}} : (uint8x16x4_t){{full, out[0], out[1], out[2]}};
        vst4q_u8(o, px);
    }
}
