# va_phim2.py [cay]: het giat phim (26/12/2026, log4: "[cards] missed" + 9-31 lan tre/10 s). Chay SAU va_phim.py.
# 1. Bao cho bo dem texture biet khung phim vua ghi (store cards), khong thi no ve lai 4 hinh cu toi lan soat ~32 khung sau.
# 2. Luong giai ma xuong uu tien 60 (duoi moi luong 59 cua game), luong con sinh ra tu no theo cung muc; xep san 12 hinh thay 6.
import os, subprocess, sys
G = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/des_nx/ban')
C = 'third_party/ps3recomp/libs/codec/'
def goc(f): return subprocess.run(['git', '-C', G, 'show', f'HEAD:{f}'], capture_output=True, check=True).stdout.decode('utf-8')
def dang(f): return open(f'{G}/{f}', encoding='utf-8', newline='').read()
def va(f, t, ds):
    for cu, moi in ds:
        assert t.count(cu) == 1, (f, t.count(cu), cu[:90]); t = t.replace(cu, moi)
    if dang(f) != t: open(f'{G}/{f}', 'w', encoding='utf-8', newline='').write(t); print('sua', f)
va(C + 'cellSail.c', goc(C + 'cellSail.c'), [
    ('            if (got) {\n                a->next = (a->next + 1) % a->nframe;\n',
     '            if (got) {\n                /* a host write: the renderer takes the texture as unchanged unless its pages are stamped (vm_cards.h) */\n'
     '                extern void vm_card_mark_range_ext(uint32_t ea, uint32_t n);\n                vm_card_mark_range_ext(buf, pitch * (u32)mi.height);\n'
     '                a->next = (a->next + 1) % a->nframe;\n'),
])
t = dang(C + 'sail_movie.cpp')
if 'svcSetThreadPriority' not in t:
    va(C + 'sail_movie.cpp', t, [
        ('#include "sail_neon.h"\n', '#include "sail_neon.h"\nextern "C" uint32_t svcSetThreadPriority(uint32_t handle, uint32_t priority);\n'),
        ('const size_t kVideoQueue = 6; ', 'const size_t kVideoQueue = 12;'),
        ('    if (m->has_video && !video_open(m)) m->has_video = false;\n\n    seek_to(',
         '#ifdef __SWITCH__\n    /* under all the game\'s threads (59, shared by time): the decoder only takes what they leave. The slices\' threads\n'
         '     * are made from here and take the same (nx_game_threads.c) */\n'
         '    fprintf(stderr, "[sail_movie] the decoder at priority 60: %x%c", (unsigned)svcSetThreadPriority(0xFFFF8000u, 60), 10);\n#endif\n'
         '    if (m->has_video && !video_open(m)) m->has_video = false;\n\n    seek_to('),
    ])
F = 'src/platform/nx_game_threads.c'
va(F, goc(F), [
    ('typedef struct { void *(*start)(void *); void *arg; } Start;', 'typedef struct { void *(*start)(void *); void *arg; s32 low; } Start;'),
    ('    free(p);\n    nx_thread_pointer_set();\n', '    free(p);\n    nx_thread_pointer_set();\n    if (s.low)      /* made by a thread under the game\'s (the movies\' decoder): with it */\n        svcSetThreadPriority(CUR_THREAD_HANDLE, (u32)s.low);\n'),
    ('    *s = (Start){start, arg};\n', '    s32 mine = 0;\n    svcGetThreadPriority(&mine, CUR_THREAD_HANDLE);\n    *s = (Start){start, arg, mine > 59 ? mine : 0};\n'),
])
print('XONG phim2')
