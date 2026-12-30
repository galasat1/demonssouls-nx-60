D=/mnt/c/port/tools/lsfg/ports/des; R=/mnt/c/port/work_x360/des; export JOBS=3
cp $R/icon_des.jpg $D/icon_des.jpg
[ "$(md5sum < $D/icon_des.jpg | cut -c1-32)" = 5437a9c78334cf393401a76e03608ca3 ] || { echo "LOI anh"; exit 1; }
python3 $D/va_icon.py || exit 1
cd ~/des_nx/ban
nice -n 19 ./build.sh > ../build3.log 2>&1 || { echo "LOI build"; tail -5 ../build3.log; exit 1; }
cp build/demonsouls_game.nro $R/des_phim_icon.nro && echo "XONG build"
