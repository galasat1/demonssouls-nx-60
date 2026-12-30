D=/mnt/c/port/tools/lsfg/ports/des; R=/mnt/c/port/work_x360/des; export JOBS=3 DEVKITPRO=/opt/devkitpro PATH=/opt/devkitpro/tools/bin:/opt/devkitpro/devkitA64/bin:$PATH
T=~/des_nx/td.txt; b() { echo "[$(date +%T)] $*" | tee -a $T; }; : > $T
cd ~/des_nx/ban
grep -n 'warning: type\|Start){' src/platform/nx_game_threads.c | head -5
python3 $D/va_phim2.py || { b "LOI va"; exit 1; }
nice -n 19 ./build.sh > ../build5.log 2>&1 || { b "LOI build"; grep -m8 -E 'error|undefined' ../build5.log; exit 1; }
cp build/demonsouls_game.nro $R/des_phim3.nro; b "XONG game $(stat -c %s build/demonsouls_game.nro) dau $(strings build/demonsouls_game.nro | grep -cE 'decoder at priority 60|linked in \(MPEG-2|had been cleared|lsfg: %.1f s|name from DES_NAME')/5"
cd ~/hoc/smo; sed -n 1855,1870p source/modes/Mini.hpp; sed -n 3672,3680p source/Utils.hpp
python3 /mnt/c/port/tools/lsfg/ports/shd/va_smo_mini.py source/modes/Mini.hpp || { b "LOI va smo"; exit 1; }
nice -n 19 make -j3 > ../smo_build.log 2>&1 || { b "LOI build smo"; grep -m8 error ../smo_build.log; exit 1; }
O=$(ls -t *.ovl out/*.ovl 2>/dev/null | head -1); cp "$O" $R/SMO_mini.ovl; b "XONG smo $O $(stat -c '%s %y' "$O")"
