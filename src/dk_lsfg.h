/* dk_lsfg.h -- LSFG x2 (dk_lsfg.cpp): the images the renderer draws, and those between them, shown by a thread and a queue of their own. */
#ifndef DK_LSFG_H
#define DK_LSFG_H
#include <deko3d.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
int dkl_wanted(void);                   /* lsfg.ini says enabled = 1 */
int dkl_start(DkDevice dev, uint32_t w, uint32_t h, DkImage const* const* real, uint32_t n);   /* 1: it owns the window from here on */
void dkl_stop(void);                    /* the renderer's queue is idle */
uint32_t dkl_begin(DkQueue game);       /* the slot (image of `real`) to draw the next frame in */
void dkl_give(DkQueue game, uint32_t slot, unsigned interval);
unsigned long long dkl_shown(void);     /* generated images shown so far */
#ifdef __cplusplus
}
#endif
#endif
