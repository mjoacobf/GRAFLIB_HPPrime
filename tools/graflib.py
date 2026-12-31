# GRAFLIB: inserta en un programa PPL las partes de la libreria grafica que usa.
#   python graflib.py add MIPROG.hpprgm [-o SALIDA.hpprgm] [--partes ABD]
#   python graflib.py list
# Sin --partes se detectan solas: las funciones QG... que llama el programa y sus dependencias.
# Se puede repetir: los bloques // ==GRAFLIB-X== anteriores se reemplazan.
import argparse, os, re, sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
PARTS = 'ABCDEF'
HEAD = re.compile(r'(?m)^(?:EXPORT[ \t]+)?([A-Za-z][A-Za-z0-9_]*)\([^()\n]*\)[ \t]*\n(?:[ \t]*\n)*BEGIN\b')


def code_only(t):
    """quita cadenas y comentarios"""
    return re.sub(r'"[^"\n]*"|//[^\n]*', lambda m: '""' if m.group(0)[0] == '"' else '', t)


def load():
    lib = {}
    for p in PARTS:
        with open(os.path.join(SRC, 'graflib_%s.txt' % p), encoding='ascii') as f:
            lib[p] = f.read().replace('\r\n', '\n')
    owner = {n: p for p in PARTS for n in HEAD.findall(lib[p])}
    return lib, owner


def called(t, owner):
    return {n for n in re.findall(r'\b(QG[A-Za-z0-9_]*)\s*\(', code_only(t)) if n in owner}


def closure(parts, lib, owner):
    need = set(parts)
    while True:
        more = {owner[n] for p in need for n in called(lib[p], owner)} - need
        if not more:
            return ''.join(sorted(need))
        need |= more


def strip_blocks(t):
    return re.sub(r'// ==GRAFLIB-([A-Z])==\n.*?// ==/GRAFLIB-\1==\n\n?', '', t, flags=re.S)


def add(path, out, parts):
    lib, owner = load()
    with open(path, encoding='ascii') as f:  # la Prime pide ASCII puro
        t = strip_blocks(f.read().replace('\r\n', '\n'))
    clash = sorted(set(HEAD.findall(t)) & set(owner))
    if clash:
        sys.exit('El programa define funciones que ya existen en GRAFLIB: ' + ', '.join(clash))
    unknown = sorted(set(re.findall(r'\b(QG[A-Za-z0-9_]*)\s*\(', code_only(t))) - set(owner) - set(HEAD.findall(t)))
    if unknown:
        sys.exit('Funciones QG que no existen en la libreria: ' + ', '.join(unknown))
    if parts:
        parts = parts.upper()
        if set(parts) - set(PARTS):
            sys.exit('Partes validas: ' + PARTS)
    else:
        parts = ''.join(sorted({owner[n] for n in called(t, owner)}))
    if not parts:
        sys.exit('El programa no llama a ninguna funcion QG: nada que insertar.')
    parts = closure(parts, lib, owner)
    missing = sorted({owner[n] for n in called(t, owner)} - set(parts))
    if missing:
        sys.exit('Faltan partes para lo que llama el programa: ' + ''.join(missing))
    m = HEAD.search(t)
    if not m:
        sys.exit('No encuentro ninguna funcion (NOMBRE() y debajo BEGIN) en el programa.')
    blocks = ''.join('// ==GRAFLIB-%s==\n%s// ==/GRAFLIB-%s==\n' % (p, lib[p].rstrip('\n') + '\n', p) for p in parts)
    res = t[:m.start()] + blocks + '\n' + t[m.start():]
    with open(out, 'w', encoding='ascii', newline='\n') as f:
        f.write(res)
    print('%s: partes %s, %d caracteres' % (out, parts, len(res)))


def listing():
    lib, owner = load()
    for p in PARTS:
        print('%s  (necesita %s): %s' % (p, closure(p, lib, owner).replace(p, '') or '-', ', '.join(HEAD.findall(lib[p]))))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add')
    a.add_argument('programa')
    a.add_argument('-o', '--salida')
    a.add_argument('--partes')
    sub.add_parser('list')
    args = ap.parse_args()
    if args.cmd == 'list':
        listing()
    else:
        add(args.programa, args.salida or args.programa, args.partes)
