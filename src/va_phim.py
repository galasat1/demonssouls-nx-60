# va_phim.py [cay]: phim .pam (MPEG-2) phat duoc tren Switch: FFmpeg gan thang (dung_ff.sh) + doi mau NEON + 3 luong giai ma. Chay SAU va_des.py.
import os, subprocess, sys
G = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/des_nx/ban')
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.expanduser('~/des_nx/ff_ra')
C = 'third_party/ps3recomp/libs/codec/'
def goc(f): return subprocess.run(['git', '-C', G, 'show', f'HEAD:{f}'], capture_output=True, check=True).stdout.decode('utf-8')
def ghi(f, t):
    p = f'{G}/{f}'
    if not os.path.exists(p) or open(p, encoding='utf-8', newline='').read() != t:
        open(p, 'w', encoding='utf-8', newline='').write(t); print('sua', f)
def va(f, t, ds):
    for cu, moi in ds:
        assert t.count(cu) == 1, (f, t.count(cu), cu[:90]); t = t.replace(cu, moi)
    ghi(f, t)

ghi(C + 'sail_neon.h', open(f'{D}/sail_neon.h', encoding='utf-8').read().replace('\r\n', '\n'))
va(C + 'ffmpeg_runtime.c', goc(C + 'ffmpeg_runtime.c'), [
    ('static void   ff_close(ff_lib l) { FreeLibrary(l); }\n#else\n#include <dlfcn.h>',
     'static void   ff_close(ff_lib l) { FreeLibrary(l); }\n#elif defined(__SWITCH__)\n'
     '/* No dlopen on Horizon: libavcodec (MPEG-2 only) is linked in, as one object whose only name is this one. */\n'
     'void ps3_ffmpeg_static(PS3FFmpeg* t);\ntypedef void* ff_lib;\n'
     'static ff_lib ff_open(const char* p) { (void)p; return NULL; }\n'
     'static void*  ff_sym(ff_lib l, const char* n) { (void)l; (void)n; return NULL; }\n'
     'static void   ff_close(ff_lib l) { (void)l; }\n#else\n#include <dlfcn.h>'),
    ('    char util_path[512], codec_path[512];\n',
     '#ifdef __SWITCH__\n    ps3_ffmpeg_static(&s_ff);\n    s_ff.av_log_set_level(AV_LOG_ERROR);\n'
     '    printf("[ffmpeg] libavcodec %u, linked in (MPEG-2 video only)\\n", s_ff.avcodec_version() >> 16);\n    return 1;\n#endif\n'
     '    char util_path[512], codec_path[512];\n'),
])
va(C + 'sail_movie.cpp', goc(C + 'sail_movie.cpp'), [
    ('#ifdef SAIL_MOVIE_FFMPEG\n#include "ffmpeg_runtime.h"\n',
     '#ifdef __SWITCH__\n#include "sail_neon.h"\n#endif\n#ifdef SAIL_MOVIE_FFMPEG\n#include "ffmpeg_runtime.h"\n'),
    ('        uint8_t* o = out + (size_t)r * w * 4;\n        for (int c = 0; c < w; c++) {\n            const int x = (c >> 1) * p.uv_step;',
     '        uint8_t* o = out + (size_t)r * w * 4;\n        int c = 0;\n#ifdef __SWITCH__\n'
     '        if (p.uv_step == 1 && &k == &kLimited) {\n            sail_neon_row(yr, ur, vr, o, w, m->coding == SAIL_MOVIE_RGBA);\n'
     '            c = w & ~15;\n            o += c * 4;\n        }\n#endif\n        for (; c < w; c++) {\n            const int x = (c >> 1) * p.uv_step;'),
    ('    d.ctx = d.ff->avcodec_alloc_context3(c);\n    d.parser =',
     '    d.ctx = d.ff->avcodec_alloc_context3(c);\n#ifdef __SWITCH__\n'
     '    if (d.ctx) {        /* 720p at 30 Mbit/s is about a core\'s work here: its slices on three */\n'
     '        d.ctx->thread_type = FF_THREAD_SLICE;\n        d.ctx->thread_count = 3;\n    }\n#endif\n    d.parser ='),
    ('    FILE* f = fopen(host_path, "rb");\n    if (!f) return nullptr;\n    SailMovie* m = new SailMovie();\n    m->f = f;\n',
     '    FILE* f = fopen(host_path, "rb");\n    if (!f) return nullptr;\n#ifdef __SWITCH__\n'
     '    setvbuf(f, nullptr, _IOFBF, 512u << 10);    /* (read 2 KB at a time, each a request to the system otherwise) */\n#endif\n'
     '    SailMovie* m = new SailMovie();\n    m->f = f;\n'),
    # do toc do giai ma: ms moi hinh (giai ma + doi mau), khong tinh luc cho hang doi
    ('    m->vq.push_back(Frame{ std::move(px), no, pos < 0 ? (double)no : pos });\n    if (m->decoded == 1 || m->decoded % 300 == 0)\n'
     '        fprintf(stderr, "[sail_movie] decoded %d frames%c", m->decoded, 10);\n',
     '    m->vq.push_back(Frame{ std::move(px), no, pos < 0 ? (double)no : pos });\n'
     '    static std::chrono::steady_clock::time_point last;\n    static double busy;\n    static size_t least = 99;\n'
     '    if (m->decoded == 1) { busy = 0; least = 99; }\n    else busy += std::chrono::duration<double, std::milli>(called - last).count();\n'
     '    if (m->started && m->vq.size() < least) least = m->vq.size();\n'
     '    if (m->decoded == 1 || m->decoded % 300 == 0) {\n'
     '        fprintf(stderr, "[sail_movie] decoded %d frames, %.1f ms on each, %d ready at the least%c", m->decoded,\n'
     '                busy / (m->decoded == 1 ? 1 : 300), (int)least, 10);\n        busy = 0;\n        least = 99;\n    }\n'
     '    last = std::chrono::steady_clock::now();\n'),
    ('    std::unique_lock<std::mutex> lk(m->mu);\n    m->cv.wait(lk, [&] { return m->stop || m->vq.size() < kVideoQueue; });\n',
     '    const auto called = std::chrono::steady_clock::now();\n    std::unique_lock<std::mutex> lk(m->mu);\n'
     '    m->cv.wait(lk, [&] { return m->stop || m->vq.size() < kVideoQueue; });\n'),
])
p = f'{G}/CMakeLists.txt'; t = open(p, encoding='utf-8', newline='').read()
if 'desnx_ffmpeg.o' not in t:
    va('CMakeLists.txt', t, [
        ('\tset(PS3RECOMP_UPNP OFF CACHE BOOL "" FORCE)\n',
         '\tset(PS3RECOMP_UPNP OFF CACHE BOOL "" FORCE)\n\t# the movies: libavcodec\'s MPEG-2 decoder, linked in (C:/port/tools/lsfg/ports/des/dung_ff.sh)\n'
         f'\tset(PS3RECOMP_FFMPEG_RUNTIME ON CACHE BOOL "" FORCE)\n\tset(PS3RECOMP_FFMPEG_INCLUDE_DIR "{R}/include" CACHE PATH "" FORCE)\n'),
        (' $<TARGET_OBJECTS:des_rung>\n', f' $<TARGET_OBJECTS:des_rung> {R}/desnx_ffmpeg.o\n'),
        ('set_source_files_properties(${DESNX_MODULE} ${UAM_OBJECT} PROPERTIES EXTERNAL_OBJECT ON GENERATED ON)\n',
         'set_source_files_properties(${DESNX_MODULE} ${UAM_OBJECT} PROPERTIES EXTERNAL_OBJECT ON GENERATED ON)\n'
         f'set_source_files_properties({R}/desnx_ffmpeg.o PROPERTIES EXTERNAL_OBJECT ON)\n'),
    ])
print('XONG phim')
