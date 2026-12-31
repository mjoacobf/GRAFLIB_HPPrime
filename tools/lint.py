# Linter PPL minimo (sin emulador): python -I tools/lint.py ARCHIVO...
import re,sys
bad=0
for fn in sys.argv[1:]:
    raw=open(fn,encoding='ascii').read()   # falla si hay no-ASCII
    out=[]
    for ln in raw.split('\n'):
        s=re.sub(r'"[^"\n]*"','""',ln)
        s=s.split('//')[0]
        out.append(s)
    code='\n'.join(out)
    errs=[]
    tok=re.findall(r'\b(BEGIN|END|IF|THEN|FOR|WHILE|DO|CASE|REPEAT|UNTIL|ELSE)\b',code)
    opens=code.count('BEGIN')
    ifs=len(re.findall(r'\bIF\b',code)); fors=len(re.findall(r'\bFOR\b',code)); wh=len(re.findall(r'\bWHILE\b',code))
    ends=len(re.findall(r'\bEND\b',code))
    ifte=len(re.findall(r'\bIFTE\b',code))
    if ends!=opens+ifs+fors+wh: errs.append('bloques: END=%d, esperado=%d (BEGIN %d IF %d FOR %d WHILE %d)'%(ends,opens+ifs+fors+wh,opens,ifs,fors,wh))
    if code.count('(')!=code.count(')'): errs.append('parentesis')
    if code.count('{')!=code.count('}'): errs.append('llaves')
    if code.count('[')!=code.count(']'): errs.append('corchetes')
    if raw.count('"')%2: errs.append('comillas impares')
    for n,l in enumerate(out,1):
        m=re.match(r'\s*LOCAL\s+(.*);',l)
        if m:
            v=[x.strip() for x in m.group(1).split(',')]
            if len(v)>8: errs.append('L%d LOCAL con %d vars'%(n,len(v)))
            for x in v:
                if x in ('i','sub','mu','f1','f2') or re.match(r'^(IF|FOR)',x): errs.append('L%d nombre malo %s'%(n,x))
        if re.search(r'\b(SIZE|IDENMAT|SUB)\([^()]*\)\[',l): errs.append('L%d indexa llamada'%n)
        if re.search(r'\]\[',l): errs.append('L%d lista anidada indexada'%n)
        if re.search(r'STEP\s+-',l): errs.append('L%d STEP negativo'%n)
        if re.search(r'\b(MEAN|SORT|SUM|MEDIAN)\(',l): errs.append('L%d funcion integrada dudosa'%n)
        if re.search(r'[A-Za-z_]\s*:=\s',l) and False: pass
    # funciones definidas antes de usarse
    defs={}
    for n,l in enumerate(out,1):
        m=re.match(r'^(EXPORT\s+)?([A-Za-z][A-Za-z0-9]*)\(([^)]*)\)\s*$',l)
        if m: defs[m.group(2)]=n
    for n,l in enumerate(out,1):
        for m in re.finditer(r'\b([A-Z][A-Z0-9]{2,})\(',l):
            nm=m.group(1)
            pass
    print(fn,'OK' if not errs else errs); bad+=bool(errs)
sys.exit(bad)
