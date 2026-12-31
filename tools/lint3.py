# Comprueba la aridad de las llamadas a funciones definidas en el mismo archivo
import re,sys
bad=0
for fn in sys.argv[1:]:
    raw=open(fn,encoding='ascii').read().replace('\r\n','\n')
    # quitar comentarios (cuidando las cadenas)
    lines=[]
    for ln in raw.split('\n'):
        out='';ins=False
        i=0
        while i<len(ln):
            c=ln[i]
            if c=='"': ins=not ins
            if not ins and ln[i:i+2]=='//': break
            out+=c;i+=1
        lines.append(out)
    text='\n'.join(lines)
    defs={}
    for m in re.finditer(r'(?m)^(?:EXPORT\s+)?([A-Za-z][A-Za-z0-9]*)\(([^)]*)\)\s*$',text):
        ps=[p for p in m.group(2).split(',') if p.strip()]
        defs[m.group(1)]=len(ps)
    errs=[]
    for name,np in defs.items():
        for m in re.finditer(r'(?<![A-Za-z0-9_])'+name+r'\(',text):
            # cabecera de definicion?
            ls=text.rfind('\n',0,m.start())+1
            if text[ls:m.start()].strip() in ('','EXPORT') and text[m.end():].split('\n',1)[0].rstrip().endswith(')') and re.match(r'\s*[A-Za-z, ]*\)\s*$',text[m.end():].split('\n',1)[0]): continue
            i=m.end();depth=1;ins=False;args=1;empty=True
            while i<len(text) and depth>0:
                c=text[i]
                if c=='"': ins=not ins; empty=False   # un texto literal tambien es un argumento
                elif not ins:
                    if c in '([{': depth+=1
                    elif c in ')]}': depth-=1
                    elif c==',' and depth==1: args+=1
                    if depth>0 and not c.isspace(): empty=False
                i+=1
            if empty: args=0
            if args!=np: errs.append((name,np,args,text.count('\n',0,m.start())+1))
    print(fn,'OK' if not errs else errs[:6]); bad+=bool(errs)
sys.exit(bad)
