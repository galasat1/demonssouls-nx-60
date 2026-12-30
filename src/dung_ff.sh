# dung_ff.sh: FFmpeg 7.1 toi gian (chi MPEG-2 video, LGPL) thanh MOT object desnx_ffmpeg.o, chi lo ten ps3_ffmpeg_static
# (phan at3_standalone cua port cung mang ten av_*/ff_*: khong duoc tron). Ra: ~/des_nx/ff_ra/{desnx_ffmpeg.o,include}
set -e
S=~/des_nx/ffmpeg_src; B=~/des_nx/ff_b; R=~/des_nx/ff_ra; D=$(dirname "$(readlink -f "$0")")
P=/opt/devkitpro/devkitA64/bin/aarch64-none-elf-; export DEVKITPRO=/opt/devkitpro PATH=/opt/devkitpro/devkitA64/bin:$PATH
CF="-march=armv8-a+crc+crypto -mtune=cortex-a57 -mtp=soft -fPIE -ffunction-sections -fdata-sections -O3 -D__SWITCH__ -D_GNU_SOURCE -I/opt/devkitpro/libnx/include"
mkdir -p $B $R; cd $B
[ -f config.h ] || nice -n 19 $S/configure --prefix=$R/goi --enable-cross-compile --cross-prefix=$P --arch=aarch64 --target-os=none \
  --extra-cflags="$CF" --extra-ldflags="-specs=/opt/devkitpro/libnx/switch.specs -fPIE -L/opt/devkitpro/libnx/lib" --extra-libs="-lnx -lm" \
  --disable-everything --disable-autodetect --disable-programs --disable-doc --disable-avdevice --disable-avformat --disable-avfilter \
  --disable-swscale --disable-swresample --disable-postproc --disable-network --disable-runtime-cpudetect --enable-static --disable-shared \
  --enable-pthreads --enable-decoder=mpeg2video --enable-parser=mpegvideo --enable-neon --enable-asm > cau_hinh.log 2>&1 || { tail -n 20 cau_hinh.log; tail -n 20 ffbuild/config.log; exit 1; }
nice -n 19 make -j3 > lam.log 2>&1 || { grep -m5 -A5 error lam.log; tail -n 20 lam.log; exit 1; }
make install-headers > /dev/null
rm -rf $R/include; cp -r $R/goi/include $R/include
${P}gcc $CF -Wall -I$R/include -c $D/ff_static.c -o ff_static.o
${P}ld -r -o tat.o ff_static.o --start-group libavcodec/libavcodec.a libavutil/libavutil.a --end-group
${P}objcopy --keep-global-symbol=ps3_ffmpeg_static tat.o $R/desnx_ffmpeg.o
echo "ten lo ra:"; ${P}nm -g --defined-only $R/desnx_ffmpeg.o; echo "con thieu:"; ${P}nm -u $R/desnx_ffmpeg.o | tr -s ' \n' ' '; echo
${P}size $R/desnx_ffmpeg.o; grep -E 'HAVE_NEON |HAVE_PTHREADS |HAVE_THREADS |CONFIG_GPL |HAVE_INTRINSICS_NEON ' config.h
