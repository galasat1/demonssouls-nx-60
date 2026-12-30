# va_man.py [cay]: bo man "Checking the game files / Preparing the shaders" luc mo game (Van 26/12/2026). Viec duoi 5 giay: khong hien gi.
# Viec dai that (thay file game, xoa cache): nen den + thanh chay, de khong tuong la treo. Kiem file va shader van chay nhu cu.
import os, subprocess, sys
G = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/des_nx/ban'); F = 'src/platform/nx_screen.c'
t = subprocess.run(['git', '-C', G, 'show', f'HEAD:{F}'], capture_output=True, check=True).stdout.decode('utf-8')
def doi(cu, moi):
    global t
    assert t.count(cu) == 1, (t.count(cu), cu[:80]); t = t.replace(cu, moi)
def cat(dau, cuoi):   # bo tu dau den truoc cuoi
    global t
    assert t.count(dau) == 1, dau; i = t.index(dau); j = t.index(cuoi, i); t = t[:i] + t[j:]
cat('''    centred(110, 56, red, "Demon's Souls");\n    centred(180''', '    if (permille < 0) permille = 0;')
doi('    const u32 red = rgb(217, 46, 31), light = rgb(217, 217, 217), grey = rgb(153, 153, 153), dark = rgb(107, 107, 107);\n'
    '    fill(0, 0, W, H, rgb(10, 10, 13));\n\n', '    const u32 light = rgb(217, 217, 217);\n    fill(0, 0, W, H, rgb(0, 0, 0));\n    (void)step; (void)s_title; (void)s_detail; (void)seconds_left;\n\n')
cat('    centred(398, 23, grey, step ? step : "");', '    framebufferEnd(&s_fb);\n}\n\n/* Something the player')
doi('    if (!s_open && built == 0 && now_ns() - s_step_t0 < 250000000ull) return s_skip_asked;',
    '    (void)built;\n    if (!s_open && now_ns() - s_step_t0 < 5000000000ull) return s_skip_asked;')
doi("    const char *base = strrchr(name, '/');", "    if (!s_open && now_ns() - s_step_t0 < 5000000000ull) return s_skip_asked;\n    const char *base = strrchr(name, '/');")
p = f'{G}/{F}'
if open(p, encoding='utf-8', newline='').read() != t: open(p, 'w', encoding='utf-8', newline='').write(t); print('sua', F)
print('XONG man')
