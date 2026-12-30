# va_des.py [cay]: LSFG x2 + HD rumble + deko3d va + Status Monitor cho demons-souls-nx 0.1.0 (Me 25/12/2026).
# Mac dinh ~/des_nx/ban. Chay lai nhieu lan van an toan (lay lai file goc tu git truoc khi va).
import os, subprocess, sys, shutil
G = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/des_nx/ban')
D = os.path.dirname(os.path.abspath(__file__))
C = '/mnt/c/port/tools'
FILES = ['src/gpu/gpu_dk.c', 'src/platform/nx_sdl3.c', 'src/platform/nx_salty.c', 'CMakeLists.txt', 'cmake/desnx_libraries.cmake']


def va(f, ds):
    p = f'{G}/{f}'
    t = subprocess.run(['git', '-C', G, 'show', f'HEAD:{f}'], capture_output=True, check=True).stdout.decode('utf-8')
    for cu, moi in ds:
        assert t.count(cu) == 1, (f, t.count(cu), cu[:100])
        t = t.replace(cu, moi)
    if open(p, encoding='utf-8', newline='').read() != t:
        open(p, 'w', encoding='utf-8', newline='').write(t)
        print('sua', f)


def chep(tu, den):
    a = open(tu, 'rb').read().replace(b'\r\n', b'\n')
    if not os.path.exists(den) or open(den, 'rb').read() != a:
        open(den, 'wb').write(a)
        print('chep', den[len(G) + 1:])


chep(f'{D}/dk_lsfg.cpp', f'{G}/src/gpu/dk_lsfg.cpp')
chep(f'{D}/dk_lsfg.h', f'{G}/src/gpu/dk_lsfg.h')

va('src/gpu/gpu_dk.c', [
    ('#include "gpu_dk_sc.h"\n', '#include "gpu_dk_sc.h"\n#include "dk_lsfg.h"\n'),
    ('    int         current;\n    uint32_t    presents;\n} Swap;',
     '    int         current;\n    uint32_t    presents;\n    int         lsfg;       /* dk_lsfg.cpp shows the images: these are its slots, and sc is NULL */\n} Swap;'),
    ('        plain = e && *e == \'1\';\n    }\n',
     '        plain = (e && *e == \'1\') || dkl_wanted();   /* (LSFG copies from them) */\n    }\n'),
    ('    s->sc = NULL;\n    if (made == s->n) {\n        DkSwapchainMaker sm;',
     '    s->sc = NULL;\n    s->lsfg = made == s->n && dkl_start(dd->dev, s->width, s->height, list, s->n);\n'
     '    if (made == s->n && !s->lsfg) {\n        DkSwapchainMaker sm;'),
    ('    if (!s->sc) {   /* (no half swap chain', '    if (!s->sc && !s->lsfg) {   /* (no half swap chain'),
    ('        if (dd->swap[i].live) dkSwapchainDestroy(dd->swap[i].sc);\n',
     '        if (dd->swap[i].live) {\n            if (dd->swap[i].lsfg) dkl_stop();\n            else dkSwapchainDestroy(dd->swap[i].sc);\n        }\n'),
    ('    dkQueueWaitIdle(dd->queue);\n    dkSwapchainDestroy(s->sc);\n',
     '    dkQueueWaitIdle(dd->queue);\n    if (s->lsfg) dkl_stop();\n    else dkSwapchainDestroy(s->sc);\n'),
    ('    if (s->sc) dkSwapchainDestroy(s->sc);\n    s->sc = NULL;\n',
     '    if (s->sc) dkSwapchainDestroy(s->sc);\n    s->sc = NULL;\n    if (s->lsfg) dkl_stop();\n    s->lsfg = 0;\n'),
    ('    if (s->current < 0) s->current = dkQueueAcquireImage(dd->queue, s->sc);\n',
     '    if (s->current < 0) s->current = s->lsfg ? (int)dkl_begin(dd->queue) : dkQueueAcquireImage(dd->queue, s->sc);\n'),
    ('    dkSwapchainSetSwapInterval(s->sc, interval);\n', '    if (!s->lsfg) dkSwapchainSetSwapInterval(s->sc, interval);\n'),
    ('    dkQueuePresentImage(dd->queue, s->sc, s->current);\n',
     '    if (s->lsfg) dkl_give(dd->queue, (uint32_t)s->current, interval);\n    else dkQueuePresentImage(dd->queue, s->sc, s->current);\n'),
])

va('src/platform/nx_sdl3.c', [
    ('/* (Not yet: the Switch Lite has no rumble.) */\n',
     '/* HD rumble (Me 25/12/2026): C:/port/tools/mau_ma_switch/rung_hd/rung_hd.cpp. cellPad.c sends 0 when the motors stop. */\n'
     'extern void rung_hd_dat(uint16_t nang, uint16_t nhe);\n'),
    ('    (void)pad; (void)low; (void)high; (void)ms;\n    return true;\n',
     '    (void)pad; (void)ms;\n    rung_hd_dat(low, high);\n    return true;\n'),
])

va('src/platform/nx_salty.c', [
    ('void nx_salty_frame(unsigned width, unsigned height)\n{\n',
     '/* LSFG (gpu/dk_lsfg.cpp): `fps` stays the game\'s own images, `ticks` the mean time between two images shown. */\n'
     'extern unsigned long long dkl_shown(void);\nstatic bool with_lsfg(volatile Block *b, u64 now, u64 hz)\n{\n'
     '    static u64 since, first;\n    static u32 real, tick;\n    const u64 made = dkl_shown();\n    if (!made)\n        return false;\n'
     '    if (!since) {\n        since = now;\n        first = made;\n        real = 0;\n    } else {\n        real++;\n    }\n'
     '    if (now - since >= hz) {\n        const u64 shown = real + (made - first);\n'
     '        tick = shown ? (u32)((now - since) / shown) : UINT32_MAX;\n        since = now;\n        first = made;\n        real = 0;\n    }\n'
     '    if (!tick)\n        return false;\n    for (int i = 0; i < 10; i++)\n        b->ticks[i] = tick;\n'
     '    b->fps_avg = (float)hz / (float)tick;\n    return true;\n}\n\nvoid nx_salty_frame(unsigned width, unsigned height)\n{\n'),
    ('    if (last) {\n', '    if (!with_lsfg(b, now, hz) && last) {\n'),
    ('    if (!b)\n        return;\n    const u64 now',
     '    if (!b)\n        return;\n'
     '    if (b->magic != MAGIC) {    /* (SaltyNX clears the page when it sees one application go and another come, after our start) */\n'
     '        static u32 again;\n        b->expected_buffers = -1;\n        b->api = 3;\n        b->magic = MAGIC;\n'
     '        if (again++ < 5)\n            nx_log("saltynx: the block had been cleared: written again (at %#x)\\n", (unsigned)((uintptr_t)b & 0xFFF));\n    }\n'
     '    const u64 now'),
    ('static void open_port(bool quiet)\n{\n    Service salty = {0};',
     '/* The forwarder gives the process one port session, which libnx keeps for "sm:" (0x10801 is then our own limit, not\n'
     ' * SaltyNX\'s: Dead Space\'s port measured it). The limit is raised, else "sm:" is let go for the time of the call. */\n'
     'static bool sessions_left(Handle limit)\n{\n    s64 now = 0, most = 0;\n'
     '    if (R_FAILED(svcGetResourceLimitCurrentValue(&now, limit, LimitableResource_Sessions)) ||\n'
     '        R_FAILED(svcGetResourceLimitLimitValue(&most, limit, LimitableResource_Sessions)))\n        return true;\n'
     '    return now < most;\n}\n\n'
     'static bool make_room(bool may_close_sm)\n{\n    u64 raw = 0;\n'
     '    if (R_FAILED(svcGetInfo(&raw, InfoType_ResourceLimit, INVALID_HANDLE, 0)))\n        return false;\n'
     '    const Handle limit = (Handle)raw;\n    bool closed = false;\n'
     '    if (!sessions_left(limit) && envIsSyscallHinted(0x7E)) {\n        s64 most = 0;\n'
     '        svcGetResourceLimitLimitValue(&most, limit, LimitableResource_Sessions);\n'
     '        const Result rc = svcSetResourceLimitLimitValue(limit, LimitableResource_Sessions, (u64)most + 4);\n'
     '        nx_log("saltynx: port sessions of the process: %d allowed, %d now (%#x)\\n", (int)most, (int)most + 4, rc);\n    }\n'
     '    if (!sessions_left(limit) && may_close_sm) {\n        smExit();\n        if (sessions_left(limit)) {\n            closed = true;\n'
     '            nx_log("saltynx: sm: let go for its session\\n");\n        } else {\n            smInitialize();\n        }\n    }\n'
     '    svcCloseHandle(limit);\n    return closed;\n}\n\n'
     'static void open_port_now(bool quiet);\nstatic void open_port(bool quiet)\n{\n'
     '    const bool closed = make_room(!quiet);      /* (at the start only: no other thread asks sm: for a service yet) */\n'
     '    open_port_now(quiet);\n    if (closed)\n        smInitialize();\n}\n\n'
     'static void open_port_now(bool quiet)\n{\n    Service salty = {0};'),
])

va('cmake/desnx_libraries.cmake', [
    ('find_library(DESNX_DEKO3D deko3d REQUIRED)\n',
     f'set(DESNX_DEKO3D "{C}/mau_ma_switch/deko3d_va/libdeko3d_va.a")   # va ro bo nho dkCmdBufClear (kb 27)\n'),
])

RUNG = f'{C}/mau_ma_switch/rung_hd'
va('CMakeLists.txt', [
    ('src/gpu/dk_store.c src/gpu/dk_ps_memo.c src/gpu/dk_shader_list.c)\n',
     'src/gpu/dk_store.c src/gpu/dk_ps_memo.c src/gpu/dk_shader_list.c src/gpu/dk_lsfg.cpp)\n'
     '\t# LSFG x2 (lsfg_switch) and HD rumble: Me 25/12/2026, C:/port/tools/lsfg/ports/des\n'
     '\tset(LSFG_SWITCH_DEKO3D ON CACHE BOOL "" FORCE)\n\tset(LSFG_SWITCH_VULKAN OFF CACHE BOOL "" FORCE)\n\tset(LSFG_SWITCH_GL OFF CACHE BOOL "" FORCE)\n'
     f'\tadd_subdirectory("{C}/lsfg/lsfg_switch" lsfg_switch)\n'
     '\tset_target_properties(lsfg_switch PROPERTIES INTERFACE_SOURCES "")   # khong dung nhip.cpp: port co bo giu nhip rieng\n'
     '\ttarget_compile_options(lsfg_switch PRIVATE -w)\n'
     f'\tadd_library(des_rung OBJECT "{RUNG}/rung_hd.cpp")\n\tset_target_properties(des_rung PROPERTIES CXX_STANDARD 20 CXX_STANDARD_REQUIRED ON)\n'
     '\ttarget_compile_definitions(des_rung PRIVATE "RUNG_TEN=\\"des\\"")\n\ttarget_compile_options(des_rung PRIVATE -w)\n'),
    ('\ttarget_compile_definitions(desnx_gpu PRIVATE _GNU_SOURCE PS3RECOMP_RSX_HAL=1 PS3_GAME_SPLIT)\n',
     '\ttarget_compile_definitions(desnx_gpu PRIVATE _GNU_SOURCE PS3RECOMP_RSX_HAL=1 PS3_GAME_SPLIT LSFG_SWITCH_DEKO3D=1)\n'
     f'\ttarget_include_directories(desnx_gpu PRIVATE "{C}/lsfg/lsfg_switch/include")\n'),
    ('\t$<TARGET_OBJECTS:desnx_rpmalloc> $<TARGET_OBJECTS:desnx_gpu_shaders>\n',
     '\t$<TARGET_OBJECTS:desnx_rpmalloc> $<TARGET_OBJECTS:desnx_gpu_shaders> $<TARGET_OBJECTS:des_rung>\n'),
    ('PRIVATE desnx_host desnx_gpu desnx_platform nx m)\n', 'PRIVATE desnx_host desnx_gpu lsfg_switch desnx_platform nx m)\n'),
    ('\t-Wl,--wrap=main -Wl,', '\t-Wl,--wrap=hidSendVibrationValues -Wl,--wrap=audoutAppendAudioOutBuffer -Wl,--wrap=audrvVoiceAddWaveBuf\n\t-Wl,--wrap=main -Wl,'),
])
# Ten nhan vat lay tu settings.txt (DES_NAME=...), khong mo ban phim cua Switch: 26/12 ban phim lam dung ca may 2/2 lan
va('src/platform/nx_osk.c', [
    ('#include <stdio.h>\n#include <string.h>\n', '#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n'),
    ('    (void)arg;\n    char prompt[', '    (void)arg;\n    const char *name = getenv("DES_NAME");\n    if (name && *name) {\n'
     '        svcSleepThread(300000000LL);    /* (the dialog is seen open for a few of the game\'s frames) */\n'
     '        uint16_t text[TEXT_MAX + 1];\n        ssize_t k = utf8_to_utf16(text, (const uint8_t*)name, TEXT_MAX);\n'
     '        if (k < 0) k = 0;\n        if (s_ask.limit && k > (ssize_t)s_ask.limit) k = s_ask.limit;\n        text[k] = 0;\n'
     '        nx_log("keyboard: the name from DES_NAME, %zd characters\\n", k);\n'
     '        cellOskDialog_host_finish(1, text, (uint32_t)k);\n        return NULL;\n    }\n'
     '    nx_log("keyboard: the console\'s is asked for\\n");\n    char prompt['),
])
print('XONG')
