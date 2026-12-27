# SPDX-License-Identifier: GPL-2.0-only
"""One scene per subprocess. Only run in a private RAM directory."""
import ctypes as c
import os
import platform
import resource
import sys
import time

from PIL import Image

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
resource.setrlimit(resource.RLIMIT_AS, (1100 << 20, 1100 << 20))
root = os.path.dirname(os.path.abspath(__file__))
# The experimental caller supplies an already curated silent 720p MP4.
if len(sys.argv) != 3 or sys.argv[1] != "--prepared":
    raise ValueError("A local prepared MP4 is required")
url = os.path.abspath(sys.argv[2])
options = {"protocol_whitelist": "file"}
dimensions = (1280, 720)
P, I = (c.c_void_p, c.c_int)

def api(lib, name, r, *a):
    f = getattr(lib, name)
    f.restype = r
    f.argtypes = a
    return f


if platform.machine() != 'aarch64' or c.sizeof(P) != 8 or sys.byteorder != 'little':
    raise RuntimeError('Unsupported architecture')
F, C, U, S = [c.CDLL('lib' + n + '.so') for n in ('avformat', 'avcodec', 'avutil', 'swscale')]
for lib, name, major in [(F, 'avformat', 63), (C, 'avcodec', 63), (U, 'avutil', 61), (S, 'swscale', 10)]:
    if api(lib, name + '_version', I)() >> 16 != major:
        raise RuntimeError('unsupported FFmpeg ABI')
p = P()
opt = P()
for key, val in options.items():
    if not api(U, 'av_dict_set', I, P, c.c_char_p, c.c_char_p, I)(c.byref(opt), key.encode(), val.encode(), 0) == 0:
        raise RuntimeError('decoder check')
mov = api(F, 'av_find_input_format', P, c.c_char_p)(b'mov')
if not mov or not api(F, 'avformat_open_input', I, P, c.c_char_p, P, P)(c.byref(p), url.encode(), mov, c.byref(opt)) == 0:
    raise RuntimeError('decoder check')
if api(U, 'av_dict_count', I, P)(opt):
    raise RuntimeError('decoder check')
d = P()
idx = api(F, 'av_find_best_stream', I, P, I, I, I, P, I)(p, 0, -1, -1, c.byref(d), 0)
if idx != 0:
    raise RuntimeError('decoder check')
if not p.value:
    raise RuntimeError()
# FFmpeg 63 LP64 field offsets. Never load these libraries inside Kodi.
streams = P.from_address(p.value + 48).value
if not streams:
    raise RuntimeError()
st = P.from_address(streams).value
if not st:
    raise RuntimeError()
par = P.from_address(st + 16).value
if not par or not I.from_address(par + 4).value == 27:
    raise RuntimeError('decoder check')
ctx = api(C, 'avcodec_alloc_context3', P, P)(d)
if not ctx or not api(C, 'avcodec_parameters_to_context', I, P, P)(ctx, par) == 0:
    raise RuntimeError('decoder check')
api(U, 'av_opt_set', I, P, c.c_char_p, c.c_char_p, I)(ctx, b'threads', b'3', 0)
if not api(C, 'avcodec_open2', I, P, P, P)(ctx, d, None) == 0:
    raise RuntimeError('decoder check')
pk = api(C, 'av_packet_alloc', P)()
fr = api(U, 'av_frame_alloc', P)()
if not pk or not fr:
    raise RuntimeError()
read = api(F, 'av_read_frame', I, P, P)
send = api(C, 'avcodec_send_packet', I, P, P)
recv = api(C, 'avcodec_receive_frame', I, P, P)
free = api(C, 'av_packet_unref', None, P)
w, h = (1280, 720)
buf = c.create_string_buffer(w * h * 3)
out = (P * 4)(c.addressof(buf))
stride = (I * 4)(w * 3)
n = k = 0
sc = None
while True:
    result = read(p, pk)
    if result < 0:
        if result != -541478725:
            raise RuntimeError('read failed')
        break
    if I.from_address(pk + 36).value != idx:
        free(pk)
        continue
    if send(ctx, pk) < 0:
        raise RuntimeError('decoder check')
    free(pk)
    status = recv(ctx, fr)
    if status == -11:
        continue
    if status < 0:
        raise RuntimeError()
    W, H, _, fmt = (I * 4).from_address(fr + 104)
    if not (W, H, fmt) == (*dimensions, 0):
        raise RuntimeError('decoder check')
    k += 1
    if not sc:
        sc = api(S, 'sws_getContext', P, I, I, I, I, I, I, I, P, P, P)(W, H, fmt, w, h, 3, 1, None, None, None)
        if not sc:
            raise RuntimeError('decoder check')
        scale = api(S, 'sws_scale', I, P, P, P, I, I, P, P)
    deadline = time.monotonic() + 25
    while n >= 64 and os.path.exists('%06d.jpg' % (n - 64)):
        if time.monotonic() > deadline:
            sys.exit(2)
        time.sleep(0.04)
    if n % 32 == 0:
        with open("/sys/class/thermal/thermal_zone0/temp") as sensor:
            temperature = int(sensor.read())
        if temperature >= 79000:
            raise RuntimeError('decoder check')
        if not os.statvfs('.').f_bavail * os.statvfs('.').f_frsize > 128 << 20:
            raise RuntimeError('decoder check')
    if not scale(sc, fr, fr + 64, 0, H, out, stride) == h:
        raise RuntimeError('decoder check')
    Image.frombytes('RGB', (w, h), buf.raw, 'raw', 'BGR').save('new', 'JPEG', quality=82)
    os.replace('new', '%06d.jpg' % n)
    n += 1
if not n:
    raise RuntimeError('empty stream')
