# build_phim.sh: va lai tu dau (va_des + va_phim), thu NEON, build ban choi, roi build GEN. Tien do ~/des_nx/td.txt
D=/mnt/c/port/tools/lsfg/ports/des; R=/mnt/c/port/work_x360/des; T=~/des_nx/td.txt; export JOBS=3
b() { echo "[$(date +%T)] $*" >> $T; }
: > $T; cd ~/des_nx
# ffmpeg: bo sysctl (libnx khong co)
if grep -q 'HAVE_SYSCTL 1' ff_b/config.h; then sed -i 's/HAVE_SYSCTL 1/HAVE_SYSCTL 0/; s/HAVE_SYSCTLBYNAME 1/HAVE_SYSCTLBYNAME 0/' ff_b/config.h; bash $D/dung_ff.sh > ff.log 2>&1 || { b "LOI ffmpeg"; exit 1; }; fi
b "ffmpeg con thieu sysctl: $(grep -c ' sysctl' ff.log 2>/dev/null)"
Q=$(find ~/tools/qemu -name 'qemu-aarch64*' -type f | head -1)
/opt/devkitpro/devkitA64/bin/aarch64-none-elf-gcc -O2 -nostdlib -static -ffreestanding -march=armv8-a -o /tmp/thu_neon $D/thu_neon.c 2>/tmp/tn.log && b "$($Q /tmp/thu_neon)" || b "thu NEON hong: $(head -c 300 /tmp/tn.log)"
python3 $D/va_des.py ~/des_nx/ban >> $T 2>&1 && python3 $D/va_phim.py ~/des_nx/ban >> $T 2>&1 || { b "LOI va"; exit 1; }
cd ban
nice -n 19 ./build.sh > ../build2.log 2>&1 || { b "LOI build"; grep -m6 -E 'error|undefined' ../build2.log >> $T; exit 1; }
cp build/demonsouls_game.nro $R/des_phim.nro
b "XONG phim, dau: $(strings build/demonsouls_game.nro | grep -cE 'linked in \(MPEG-2|had been cleared|lsfg: %.1f s|name from DES_NAME')/4 $(stat -c %s build/demonsouls_game.nro)"
