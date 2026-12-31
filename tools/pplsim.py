# Simulador minimo de PPL (HP Prime) en Python, para probar la LOGICA de los modulos sin emulador.
# No sustituye al emulador: no detecta todos los errores de sintaxis propios de la calculadora.
#
#   from pplsim import Sim
#   s = Sim('REGR.hpprgm'); s.g['M1'] = s.mat([[..],..])
#   s.choose = [1, 0]; s.inputs = [None, ...]   # None = aceptar valores por defecto, 0 = cancelar, [..] = valores
#   s.run('REGR'); print(s.out); s.pages  (textos dibujados por pagina)
import re, math, copy, random
from scipy import stats
from math import comb


class PList(list):
    pass


class PMat(list):
    """matriz: lista de filas"""


class Ret(Exception):
    def __init__(self, v): self.v = v


def clone(v):
    if isinstance(v, PMat): return PMat([list(r) for r in v])
    if isinstance(v, PList): return PList([clone(x) for x in v])
    return v


def fmt(v):
    if isinstance(v, str): return v
    if isinstance(v, bool): v = int(v)
    if isinstance(v, (int,)): return str(v)
    if isinstance(v, float):
        if v == int(v) and abs(v) < 1e15: return str(int(v))
        return ('%.12g' % v)
    if isinstance(v, PList): return '{' + ','.join(fmt(x) for x in v) + '}'
    if isinstance(v, PMat): return '[' + ','.join('[' + ','.join(fmt(x) for x in r) + ']' for r in v) + ']'
    return str(v)


def add(a, b):
    if isinstance(a, str) or isinstance(b, str): return fmt(a) + fmt(b)
    if isinstance(a, PList) or isinstance(b, PList): raise TypeError('suma de lista')
    return a + b


def eq(a, b):
    if isinstance(a, str) != isinstance(b, str): return 0
    return int(a == b)


def num(x):
    if isinstance(x, str): raise TypeError('texto usado como numero: %r' % x)
    return x


def div(a, b):
    if b == 0: raise ZeroDivisionError('division por 0')
    return num(a) / num(b)


def power(a, b):
    r = num(a) ** num(b)
    if isinstance(r, complex): raise ValueError('potencia compleja')
    return r


def idx(c, *ks):
    for k in ks:
        if k != int(k): raise IndexError('indice no entero %r' % k)
    k = int(ks[0])
    if k < 1 or k > len(c): raise IndexError('indice %d fuera de 1..%d' % (k, len(c)))
    if isinstance(c, str): raise TypeError('indexar texto')
    if len(ks) == 2:
        row = c[k - 1]; j = int(ks[1])
        if j < 1 or j > len(row): raise IndexError('columna %d fuera de 1..%d' % (j, len(row)))
        return row[j - 1]
    if isinstance(c, PMat): return PList(c[k - 1])
    return c[k - 1]


def setidx(c, val, *ks):
    k = int(ks[0])
    if len(ks) == 2:
        j = int(ks[1])
        if not (1 <= k <= len(c) and 1 <= j <= len(c[k - 1])): raise IndexError('asignar [%d,%d]' % (k, j))
        c[k - 1][j - 1] = clone(val)
    else:
        if k == len(c) + 1: c.append(clone(val))
        else:
            if not 1 <= k <= len(c): raise IndexError('asignar [%d] en largo %d' % (k, len(c)))
            c[k - 1] = clone(val)


TOK = re.compile(r'\s+|//[^\n]*|"[^"\n]*"|\d+\.?\d*(?:E-?\d+)?|[A-Za-z_][A-Za-z0-9_]*|:=|==|<>|<=|>=|[-+*/^(){}\[\],;<>#]')


def tokenize(src):
    out = []; p = 0
    while p < len(src):
        m = TOK.match(src, p)
        if not m: raise SyntaxError('token raro: %r linea %d' % (src[p:p + 20], src.count('\n', 0, p) + 1))
        t = m.group(0)
        if not (t.isspace() or t.startswith('//')): out.append((t, src.count('\n', 0, p) + 1))
        p = m.end()
    return out


class Parser:
    def __init__(self, toks, glob):
        self.t = toks; self.i = 0; self.glob = glob

    def peek(self, k=0):
        return self.t[self.i + k][0] if self.i + k < len(self.t) else None

    def take(self, x=None):
        t = self.peek()
        if x is not None and t != x:
            raise SyntaxError('esperaba %r y hay %r (linea %d)' % (x, t, self.t[min(self.i, len(self.t) - 1)][1]))
        self.i += 1; return t

    # ---- expresiones ----
    def expr(self):
        a = self.and_()
        while self.peek() == 'OR':
            self.take(); a = 'int(bool(%s) or bool(%s))' % (a, self.and_())
        return a

    def and_(self):
        a = self.not_()
        while self.peek() == 'AND':
            self.take(); a = 'int(bool(%s) and bool(%s))' % (a, self.not_())
        return a

    def not_(self):
        if self.peek() == 'NOT':
            self.take(); return 'int(not (%s))' % self.not_()
        return self.cmp()

    def cmp(self):
        a = self.add()
        while self.peek() in ('==', '<>', '<', '>', '<=', '>='):
            o = self.take(); b = self.add()
            if o == '==': a = 'eq(%s,%s)' % (a, b)
            elif o == '<>': a = 'int(not eq(%s,%s))' % (a, b)
            else: a = 'int(num(%s) %s num(%s))' % (a, o, b)
        return a

    def add(self):
        a = self.mul()
        while self.peek() in ('+', '-'):
            o = self.take(); b = self.mul()
            a = 'add(%s,%s)' % (a, b) if o == '+' else '(num(%s)-num(%s))' % (a, b)
        return a

    def mul(self):
        a = self.unary()
        while self.peek() in ('*', '/', 'MOD'):
            o = self.take(); b = self.unary()
            if o == '*': a = '(num(%s)*num(%s))' % (a, b)
            elif o == '/': a = 'div(%s,%s)' % (a, b)
            else: a = '(num(%s)%%num(%s))' % (a, b)
        return a

    def unary(self):
        if self.peek() == '-':
            self.take(); return '(-num(%s))' % self.unary()
        return self.pw()

    def pw(self):
        a = self.post()
        if self.peek() == '^':
            self.take(); a = 'power(%s,%s)' % (a, self.unary())
        return a

    def post(self):
        a = self.prim()
        while self.peek() == '[':
            self.take(); ks = [self.expr()]
            while self.peek() == ',':
                self.take(); ks.append(self.expr())
            self.take(']'); a = 'idx(%s,%s)' % (a, ','.join(ks))
        return a

    def args(self):
        out = []
        if self.peek() == ')':
            self.take(); return out
        while True:
            out.append(self.expr())
            if self.peek() == ',': self.take(); continue
            self.take(')'); return out

    def prim(self):
        t = self.take()
        if t[0] == '"': return repr(t[1:-1])
        if t[0].isdigit(): return t
        if t == '(':
            a = self.expr(); self.take(')'); return '(%s)' % a
        if t == '{':
            out = []
            while self.peek() != '}':
                out.append(self.expr())
                if self.peek() == ',': self.take()
            self.take('}'); return 'PList([%s])' % ','.join('clone(%s)' % x for x in out)
        if t == '[':
            rows = []
            while self.peek() != ']':
                self.take('['); r = [self.expr()]
                while self.peek() == ',': self.take(); r.append(self.expr())
                self.take(']'); rows.append('[%s]' % ','.join(r))
                if self.peek() == ',': self.take()
            self.take(']'); return 'PMat([%s])' % ','.join(rows)
        if not re.match(r'[A-Za-z_]', t): raise SyntaxError('inesperado %r linea %d' % (t, self.t[self.i - 1][1]))
        if self.peek() == '(':
            self.take()
            if t == 'INPUT':
                self.take('{'); names = []
                while self.peek() != '}':
                    if self.peek() == '{':   # {var,[tipos]}
                        self.take(); names.append(self.take())
                        while self.take() != '}': pass
                        if self.peek() == ',': self.take()
                        continue
                    names.append(self.take())
                    if self.peek() == '[':
                        while self.take() != ']': pass
                    if self.peek() == ',': self.take()
                self.take('}'); self.take(',')
                rest = self.args()
                return '(%s)' % ' or '.join(['0']) if False else '_INPUT(%r, [%s], locals())' % (names, ','.join(rest)) + '#IN#' + ','.join(names) + '#'
            if t == 'IFTE':
                a = self.args(); return '((%s) if (%s) else (%s))' % (a[1], a[0], a[2])
            return 'F_%s(%s)' % (t, ','.join(self.args()))
        if re.match(r'^[LMG]\d$', t): return 'G[%r]' % t
        if t == 'HAngle': return "G['HAngle']"
        if t == 'GETKEY': return 'F_GETKEY()'
        if t == 'RANDOM': return 'F_RANDOM()'
        if t in ('X', 'Y', 'K'): return "G['%s']" % t
        return 'v_' + t

    # ---- sentencias ----
    def block(self, ind, ends):
        out = []
        while self.peek() not in ends:
            out += self.stmt(ind)
        if not out: out = [ind + 'pass']
        return out

    def stmt(self, ind):
        t = self.peek()
        if t == 'LOCAL':
            self.take(); out = []
            while True:
                n = self.take(); init = '0'
                if self.peek() == ':=':
                    self.take(); init = self.expr()
                out.append(ind + 'v_%s = %s' % (n, init))
                if self.take() == ';': return out
        if t == 'IF':
            self.take(); c = self.expr(); self.take('THEN')
            pre, c = self.inp(c, ind)
            out = pre + [ind + 'if %s:' % c] + self.block(ind + ' ', ('ELSE', 'END'))
            if self.take() == 'ELSE':
                out += [ind + 'else:'] + self.block(ind + ' ', ('END',)); self.take('END')
            self.take(';'); return out
        if t == 'FOR':
            self.take(); v = 'v_' + self.take(); self.take('FROM'); a = self.expr()
            d = self.take(); b = self.expr(); st = '1' if d == 'TO' else '-1'
            if self.peek() == 'STEP': self.take(); st = self.expr() if d == 'TO' else '-(%s)' % self.expr()
            self.take('DO'); self.nf = getattr(self, 'nf', 0) + 1; e = '_e%d' % self.nf; sp = '_s%d' % self.nf
            body = self.block(ind + ' ', ('END',)); self.take('END'); self.take(';')
            return [ind + '%s = %s' % (v, a), ind + '%s = %s; %s = %s' % (e, b, sp, st),
                    ind + 'while (%s <= %s if %s > 0 else %s >= %s):' % (v, e, sp, v, e)] + body + [ind + ' %s += %s' % (v, sp)]
        if t == 'WHILE':
            self.take(); c = self.expr(); self.take('DO'); body = self.block(ind + ' ', ('END',)); self.take('END'); self.take(';')
            return [ind + 'while %s:' % c] + body
        if t == 'REPEAT':
            self.take(); body = self.block(ind + ' ', ('UNTIL',)); self.take('UNTIL'); c = self.expr(); self.take(';')
            return [ind + 'while True:'] + body + [ind + ' if %s: break' % c]
        if t == 'BREAK':
            self.take(); self.take(';'); return [ind + 'break']
        if t == 'RETURN':
            self.take()
            if self.peek() == ';': self.take(); return [ind + 'return 0']
            a = self.expr(); self.take(';'); return [ind + 'return clone(%s)' % a]
        if t == 'CHOOSE' and self.peek(1) == '(':
            self.take(); self.take('('); v = self.expr(); self.take(','); a = self.args(); self.take(';')
            return [ind + '%s = _CHOOSE(%s)' % (v, ','.join(a))]
        if t in ('EDITLIST', 'EDITMAT'):
            self.take(); self.take('('); a = self.args(); self.take(';'); return [ind + 'pass']
        a = self.expr()
        if self.peek() == ':=':
            self.take(); b = self.expr(); self.take(';')
            pre, b = self.inp(b, ind)
            m = re.match(r'^idx\((.*)\)$', a)
            if m:
                parts = split(m.group(1))
                return pre + [ind + 'setidx(%s,%s,%s)' % (parts[0], b, ','.join(parts[1:]))]
            return pre + [ind + '%s = clone(%s)' % (a, b)]
        self.take(';')
        pre, a = self.inp(a, ind)
        if re.match(r'^(v_\w+)$', a): a = 'F_%s()' % a[2:]
        return pre + [ind + a]

    def inp(self, c, ind):
        pre = []
        m = re.search(r"_INPUT\((\[[^\]]*\]), \[.*\], locals\(\)\)#IN#([^#]*)#", c)
        while m:
            names = m.group(2).split(',')
            call = c[m.start():c.index('#IN#', m.start())]
            call = call.replace('locals())', '[%s])' % ','.join('v_' + n for n in names))
            pre.append(ind + '_r, _vals = %s' % call)
            pre.append(ind + '%s, = _vals' % ', '.join('v_' + n for n in names))
            c = c[:m.start()] + '_r' + c[m.end():]
            m = re.search(r"_INPUT\((\[[^\]]*\]), \[.*\], locals\(\)\)#IN#([^#]*)#", c)
        return pre, c


def split(s):
    out = []; d = 0; cur = ''; q = None
    for ch in s:
        if q:
            cur += ch
            if ch == q: q = None
            continue
        if ch in '\'"': q = ch
        if ch in '([{': d += 1
        if ch in ')]}': d -= 1
        if ch == ',' and d == 0: out.append(cur); cur = ''
        else: cur += ch
    out.append(cur); return out


class Sim:
    def __init__(self, fn):
        src = open(fn, encoding='ascii').read().replace('\r\n', '\n')
        src = re.sub(r'(?m)^#pragma.*$', '', src)
        self.toks = tokenize(src)
        self.g = {}
        for p in 'LM':
            for k in range(10): self.g[p + str(k)] = PList() if p == 'L' else PMat([[0]])
        for k in range(10): self.g['G%d' % k] = 0
        self.g['HAngle'] = 1
        self.out = []; self.pages = []; self.cur = []; self.msgs = []
        self.choose = []; self.inputs = []; self.log = []; self.over = []
        self.env = self.builtins()
        self.compile()

    def mat(self, rows): return PMat([list(r) for r in rows])

    def lst(self, v): return PList(v)

    def compile(self):
        P = Parser(self.toks, self.g); code = []
        while P.peek() is not None:
            if P.peek() == 'EXPORT': P.take()
            name = P.take()
            P.take('('); ps = []
            while P.peek() != ')':
                ps.append(P.take())
                if P.peek() == ',': P.take()
            P.take(')'); P.take('BEGIN')
            body = P.block(' ', ('END',)); P.take('END'); P.take(';')
            code.append('def F_%s(%s):' % (name, ','.join('v_' + p for p in ps)))
            code += [' ' + ('v_%s = clone(v_%s)' % (p, p)) for p in ps]
            code += body + [' return 0', '']
        self.py = '\n'.join(code)
        exec(compile(self.py, 'ppl', 'exec'), self.env)
        # paginas: QGNV cierra la pagina actual
        if 'F_QGNV' in self.env: self.env['F_QGNV'] = self.newpage

    def newpage(self):
        self.pages.append(self.cur); self.cur = []; return 0

    def run(self, name, *a):
        return self.env['F_' + name](*a)

    def builtins(self):
        s = self

        def CHOOSE(title, *opts):
            if len(opts) == 1 and isinstance(opts[0], PList): opts = list(opts[0])
            if len(opts) > 15: raise SyntaxError('CHOOSE demasiado largo')
            v = s.choose.pop(0) if s.choose else 0
            s.log.append('CHOOSE %s -> %s' % (title, opts[v - 1] if v else 'Esc'))
            if v > len(opts): raise ValueError('opcion %d no existe en %s' % (v, title))
            return v

        def INPUT(names, rest, cur):
            title = rest[0]
            if len(rest) >= 5 and len(rest[1]) != len(names): raise ValueError('INPUT %s: etiquetas != variables' % title)
            for k in rest[1:]:
                if len(k) != len(names): raise ValueError('INPUT %s: listas de distinto largo %r' % (title, k))
            v = s.inputs.pop(0) if s.inputs else None
            s.log.append('INPUT %s %s' % (title, v))
            if v is None: return 1, list(cur)
            if v == 0: return 0, list(cur)
            if len(v) != len(names): raise ValueError('INPUT %s espera %d valores %s' % (title, len(names), names))
            return 1, [clone(x) for x in v]

        def SIZE(x):
            if isinstance(x, PMat): return PList([len(x), len(x[0])])
            return len(x)

        def MAKEMAT(v, r, c):
            if r < 1 or c < 1: raise ValueError('MAKEMAT %r x %r' % (r, c))
            return PMat([[v] * int(c) for _ in range(int(r))])

        def CONCAT(a, b):
            if isinstance(a, str): return a + b
            return PList([clone(x) for x in a] + ([clone(x) for x in b] if isinstance(b, PList) else [b]))

        def MID(t, p, n=None):
            p = int(p)
            if n is None: return t[p - 1:]
            if n <= 0: return t[p - 1:] if n == 0 else ''
            return t[p - 1:p - 1 + int(n)]

        def ROUND(x, d):
            r = round(num(x) + 0.0, int(d))
            return int(r) if r == int(r) and abs(r) < 1e15 else r

        def TYPE(x):
            if isinstance(x, str): return 2
            if isinstance(x, PList): return 6
            if isinstance(x, PMat): return 4
            return 0

        def LN(x):
            if x <= 0: raise ValueError('LN de %r' % x)
            return math.log(x)

        def PRINT(*a):
            if a: s.out.append(fmt(a[0]))
            return 0

        def MSGBOX(t, *a): s.msgs.append(t); return 1

        def TEXTSIZE(t, f): return PList([int(len(fmt(t)) * {1: 5.2, 2: 6.2, 3: 7.2}.get(f, 8)), 14])

        def TEXTOUT_P(t, x, y, f=2, *a):
            t = fmt(t)
            s.cur.append((int(x), int(y), t))
            w = TEXTSIZE(t, f)[0]
            if x + w > 345: s.over.append((x + w, t))
            if y > 236: s.over.append(('y%d' % y, t))
            return 0

        def EXPR(t):
            py = re.sub(r'\^', '**', t)
            ns = dict(X=s.g.get('X', 0), K=s.g.get('K', 0), Y=s.g.get('Y', 0), EXP=math.exp, LN=math.log,
                      SQRT=math.sqrt, ABS=abs, SIN=math.sin, COS=math.cos, COMB=comb)
            return float(eval(py, {'__builtins__': {}}, ns))

        def BINOMIAL_CDF(n, p, k):
            return float(stats.binom.cdf(k, n, p))

        def nop(*a): return 0

        def cdf(d):
            return lambda *a: float(d.cdf(a[-1], *a[:-1]))

        def icdf(d):
            def f(*a):
                if not 0 < a[-1] < 1: raise ValueError('icdf p=%r' % a[-1])
                return float(d.ppf(a[-1], *a[:-1]))
            return f

        def NCDF(*a):
            if len(a) == 1: return float(stats.norm.cdf(a[0]))
            return float(stats.norm.cdf(a[2], a[0], math.sqrt(a[1])))
        keys = iter([])

        def GETKEY():
            s._k = not getattr(s, '_k', False)
            return -1 if s._k else 8
        env = dict(PList=PList, PMat=PMat, clone=clone, add=add, eq=eq, num=num, div=div, power=power, idx=idx, setidx=setidx,
                   G=self.g, _CHOOSE=CHOOSE, _INPUT=INPUT)
        b = dict(SIZE=SIZE, MAKEMAT=MAKEMAT, CONCAT=CONCAT, MID=MID, ROUND=ROUND, TYPE=TYPE, LN=LN, PRINT=PRINT, MSGBOX=MSGBOX,
                 TEXTSIZE=TEXTSIZE, TEXTOUT_P=TEXTOUT_P, EXPR=EXPR, GETKEY=GETKEY, RANDOM=lambda: random.random(), BINOMIAL_CDF=BINOMIAL_CDF, SIGN=lambda x: (x > 0) - (x < 0), UPPER=lambda t: t.upper(),
                 RECT=nop, RECT_P=nop, LINE_P=nop, DIMGROB_P=nop, BLIT_P=nop, WAIT=lambda *a: 8,
                 MAKELIST=None, ABS=abs, BITAND=lambda a, b: int(a) & int(b), SQRT=lambda x: math.sqrt(x), EXP=math.exp, ATAN=math.atan, SIN=math.sin, COS=math.cos, IP=lambda x: int(x), CEILING=math.ceil, FLOOR=math.floor,
                 MAX=lambda a, b: max(a, b), MIN=lambda a, b: min(a, b), COMB=lambda a, b: comb(int(a), int(b)) if 0 <= b <= a else 0,
                 CHAR=lambda n: chr(int(n)), STRING=fmt, INSTRING=lambda a, b: (a.find(b) + 1), RIGHT=lambda t, n: t[-int(n):] if n else '',
                 LEFT=lambda t, n: t[:int(n)], DIM=SIZE, ASIN=math.asin, LOG=math.log10, RGB=lambda *a: 0,
                 STUDENT_CDF=cdf(stats.t), STUDENT_ICDF=icdf(stats.t), FISHER_CDF=cdf(stats.f), FISHER_ICDF=icdf(stats.f),
                 CHISQUARE_CDF=cdf(stats.chi2), CHISQUARE_ICDF=icdf(stats.chi2), NORMALD_CDF=NCDF,
                 NORMALD_ICDF=icdf(stats.norm))
        # la Prime real da "entrada no valida" si CHISQUARE/FISHER reciben gl con decimales
        def intgl(f, ng):
            def g(*a):
                if any(abs(x - round(x)) > 1e-9 for x in a[:ng]):
                    raise ValueError('gl no entero en CHISQUARE/FISHER: %r' % (a,))
                return f(*a)
            return g
        for k, ng in (('CHISQUARE_CDF', 1), ('CHISQUARE_ICDF', 1), ('FISHER_CDF', 2), ('FISHER_ICDF', 2)):
            b[k] = intgl(b[k], ng)
        for k, v in b.items():
            if v is not None: env['F_' + k] = v
        return env


# MAKELIST necesita evaluar la expresion por cada valor: se traduce a una comprension
_orig_prim = Parser.prim


def _prim(self):
    if self.peek() == 'MAKELIST' and self.peek(1) == '(':
        self.take(); self.take('(')
        e = self.expr(); self.take(',')
        v = self.take(); self.take(',')
        rest = self.args()
        a, b = rest[0], rest[1]
        return 'PList([clone(%s) for v_%s in range(int(%s), int(%s)+1)])' % (e, v, a, b)
    return _orig_prim(self)


Parser.prim = _prim
