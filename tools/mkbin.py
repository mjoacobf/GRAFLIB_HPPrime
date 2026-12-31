# Empaqueta un .hpprgm de texto en el formato binario que guarda el emulador, para cargarlo SIN pegar:
#   python -I tools/mkbin.py MODULO.hpprgm plantilla_stub.hpprgm salida.hpprgm [NOMBRE_EXPORT]
# plantilla = un programa VACIO guardado por el emulador (1152 bytes). Formato medido: registro
# [u32 len][9b 00 c0 00][texto UTF-16LE][00 00] insertado en 0x90 y su tamano sumado a los u32 de 0x30 y 0x38.
import sys, re, struct
src, stub, out = sys.argv[1:4]
t = open(src, encoding='ascii').read().replace('\r\n', '\n')
if len(sys.argv) > 4:
    t, n = re.subn(r'(?m)^EXPORT [A-Za-z0-9]+\(\)', 'EXPORT %s()' % sys.argv[4], t)
    assert n == 1
b = bytearray(open(stub, 'rb').read())
assert len(b) == 1152 and b[0x90:0x94] == bytes([0xec, 3, 0, 0]), 'plantilla inesperada'
tx = t.encode('utf-16le')
rec = struct.pack('<I', len(tx) + 6) + bytes([0x9b, 0, 0xc0, 0]) + tx + b'\0\0'
for off in (0x30, 0x38):
    struct.pack_into('<I', b, off, struct.unpack_from('<I', b, off)[0] + len(rec))
b[0x90:0x90] = rec
open(out, 'wb').write(b)
print(out, len(b))
