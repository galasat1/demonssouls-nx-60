# va_icon.py [cay]: icon Van chon (26/12/2026), icon_des.jpg 256x256 canh file nay -> assets/icon.jpg. Chay sau va_phim.py.
import os, sys
G = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/des_nx/ban')
b = open(os.path.dirname(os.path.abspath(__file__)) + '/icon_des.jpg', 'rb').read(); p = G + '/assets/icon.jpg'
if open(p, 'rb').read() != b: open(p, 'wb').write(b); print('sua icon')
print('XONG icon')
