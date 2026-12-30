D=/mnt/c/port/tools/lsfg/ports/des; R=/mnt/c/port/work_x360/des; export JOBS=3
python3 $D/va_man.py || exit 1
cd ~/des_nx/ban
git diff --stat -- src/platform/nx_screen.c; git diff -- src/platform/nx_screen.c | grep '^+'
nice -n 19 ./build.sh > ../build4.log 2>&1 || { echo "LOI build"; grep -m8 -E 'error|undefined' ../build4.log; exit 1; }
grep -A3 'nx_screen.c.*warning' ../build4.log | head
cp build/demonsouls_game.nro $R/des_phim2.nro && echo "XONG build"
echo "chu cu con: $(strings build/demonsouls_game.nro | grep -cE 'Based on DemonSoulsNX|elapsed, about|PlayStation 3, 2009')"
echo "ban va: $(strings build/demonsouls_game.nro | grep -cE 'linked in \(MPEG-2|had been cleared|lsfg: %.1f s|name from DES_NAME')/4"
