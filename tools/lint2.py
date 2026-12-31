# Comprueba que cada variable en minuscula usada en una funcion este declarada (parametro, LOCAL o variable de FOR)
# python -I tools/lint2.py ARCHIVO...
import re,sys
KW=set('BEGIN END IF THEN ELSE FOR FROM TO DOWNTO STEP DO WHILE REPEAT UNTIL RETURN LOCAL EXPORT NOT AND OR CASE DEFAULT BREAK CONTINUE'.split())
bad=0
for fn in sys.argv[1:]:
    raw=open(fn,encoding='ascii').read().replace('\r\n','\n')
    code=[]
    for ln in raw.split('\n'):
        s=re.sub(r'"[^"\n]*"','""',ln).split('//')[0]
        code.append(s)
    text='\n'.join(code)
    # separar funciones: cabecera  nombre(params)\nBEGIN ... \nEND;  (nivel superior)
    funcs=re.findall(r'(?m)^(?:EXPORT\s+)?([A-Za-z][A-Za-z0-9]*)\(([^)]*)\)\s*\nBEGIN\n(.*?)\n(?=END;\n)',text,flags=re.S)
    errs=[]
    for name,params,body in funcs:
        decl=set(p.strip() for p in params.split(',') if p.strip())
        for m in re.finditer(r'LOCAL\s+([^;]*);',body):
            decl|=set(x.strip() for x in m.group(1).split(','))
        for m in re.finditer(r'\bFOR\s+([A-Za-z][A-Za-z0-9]*)\s+FROM',body):
            decl.add(m.group(1))
        # MAKELIST(expr, var, a, b): la 2a variable es de bucle
        for m in re.finditer(r'MAKELIST\(.*?,\s*([a-z][A-Za-z0-9]*)\s*,\s*[^,]+,[^,)]+\)',body):
            decl.add(m.group(1))
        used=set(re.findall(r'\b([a-z][A-Za-z0-9]*)\b',body))
        miss=sorted(u for u in used if u not in decl and u not in KW)
        if miss: errs.append((name,miss))
    print(fn,'OK' if not errs else errs)
    bad+=bool(errs)
sys.exit(bad)
