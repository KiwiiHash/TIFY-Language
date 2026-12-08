import ast
import re
import sys
import os


MAXBUDGET = 1000000   

class Err(Exception):
    pass


class LoopExit(Exception):
    pass


RX_SHOW   = re.compile(r'^show\s*\[\s*(\d+)\s*\]\s*\((.*)\)$')
RX_SHOW2  = re.compile(r'^show\s*\(')
RX_HANDLE = re.compile(r'^\[handle\s*\[\s*(\d+)\s*\]\s*\(\s*(\w*)\s*\)\]$')
RX_MATH   = re.compile(r'^\[math\s+(.+?)\]$')
RX_MOD    = re.compile(r'^\[math\.modify\s*\((.+)\)\s*([A-Za-z_]\w*)\s*\]$')


RX_SDN = re.compile(r'^type\.reg\s+(\w+)\s*\(\s*unite\s*:\s*(.+?)\s*\)$')
RX_SDA = re.compile(r'^type\.reg\s*\(\s*unite\s*:\s*(.+?)\s*\)$')
RX_MD  = re.compile(r'^type\.math\s+([A-Za-z_]\w*)\s*\(\s*unite\s*:\s*(.+?)\s*\)$')
RX_NDN = re.compile(r'^type\.(\w+)\s+(\w+)\s*\(\s*unite\s*:\s*(.+?)\s*\)$')
RX_NDA = re.compile(r'^type\.(\w+)\s*\(\s*unite\s*:\s*(.+?)\s*\)$')


_C = r'(greater_equal|less_equal|not_equal|greater|less|equal)'

RX_IF  = re.compile(r'^if\s+(.+?)\s*\(' + _C + r'\)\s*(.+?)\s*:\s*$')
RX_BIF = re.compile(r'^but_if\s+(.+?)\s*\(' + _C + r'\)\s*(.+?)\s*:\s*$')
RX_EL  = re.compile(r'^else_try\s*:\s*$')


RX_LX = re.compile(r'^type\.argument\s+loop\b')
RX_LE = re.compile(r'^type\.argument\s+loop\s*\(\s*end\s*\)$')
RX_LI = re.compile(r'^type\.argument\s+loop\s*\(\s*\)\s*:$')
RX_LC = re.compile(r'^type\.argument\s+loop\s*\(\s*\[\s*if\s+(.+?)\s*\('
                   + _C + r'\)\s*(.+?)\s*\]\s*\)\s*:$')


RX_BAD = re.compile(r'^[A-Za-z_]\w*\s*=')


CMP = {
    'greater':       lambda a, b: a >  b,
    'less':          lambda a, b: a <  b,
    'equal':         lambda a, b: a == b,
    'greater_equal': lambda a, b: a >= b,
    'less_equal':    lambda a, b: a <= b,
    'not_equal':     lambda a, b: a != b,
}


OK_AST = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
    ast.UAdd, ast.USub,
)


def _pm(expr):
    try:
        t = ast.parse(expr.strip(), mode='eval')
    except SyntaxError:
        raise Err('malformed syntax')
    for n in ast.walk(t):
        if isinstance(n, OK_AST) == False:
            raise Err('malformed syntax')
        if isinstance(n, ast.Constant):
            if isinstance(n.value, bool) or not isinstance(n.value, (int, float)):
                raise Err('malformed syntax')
    return t



def _cm(expr, V):
    t = _pm(expr)
    for n in ast.walk(t):
        if isinstance(n, ast.Name):
            if n.id not in V:
                raise Err("variable doesn't exist")
            if V[n.id]['type'] != 'variable':
                raise Err('type mismatch')


def _cmt(name, V):
    if name not in V:
        raise Err("variable doesn't exist")
    if V[name]['type'] != 'variable':
        raise Err('type mismatch: cannot modify string with math')


def _em(expr, V):
    t = _pm(expr)
    e = {}
    for n in ast.walk(t):
        if isinstance(n, ast.Name) and n.id not in e:
            if n.id not in V:
                raise Err("variable doesn't exist")
            if V[n.id]['type'] != 'variable':
                raise Err('type mismatch')
            e[n.id] = V[n.id]['value']
    try:
        return eval(compile(t, '<tinyf>', 'eval'),
                    {'__builtins__': {}}, e)
    except ZeroDivisionError:
        raise Err('division by zero')
    except Err:
        raise
    except Exception:
        raise Err('malformed syntax')


def emit(s):
    sys.stdout.write(s + '\n')


def fmt(v):
    return str(int(v)) if type(v) == float and v.is_integer() else str(v)


def _po(t):
    t = t.strip()
    q = (len(t) >= 2 and t[0] in '"\'' and t[-1] == t[0])
    if q:
        try:
            v = ast.literal_eval(t)
          
        except:
            raise Err('malformed syntax')
        if not isinstance(v, str):
            raise Err('malformed syntax')
        return ('lit', v)
    if re.fullmatch(r'-?\d+', t):        return ('lit', int(t))
    if re.fullmatch(r'-?\d+\.\d+', t):   return ('lit', float(t))
    if re.fullmatch(r'[A-Za-z_]\w*', t): return ('var', t)
    raise Err('malformed syntax')


def _pc(m):
    return (_po(m.group(1)), m.group(2), _po(m.group(3)))


def _cc(c, V):
    bad = [o for o in c[::2] if o[0] == 'var' and o[1] not in V]
    if bad:
        raise Err("variable doesn't exist")


def _ov(o, V):
    k, p = o
    if k == 'lit':
        return p
    if p not in V:
        raise Err("variable doesn't exist")
    return V[p]['value']


def _ec(c, V):
    l, op, r = c
    a = _ov(l, V)
    b = _ov(r, V)
    try:
        return CMP[op](a, b)
    except TypeError:
        raise Err('type mismatch')


def _rl(src):
    out = []
    l = 0
    for raw in src.splitlines():
        l += 1
        if not raw.strip():
            continue
        if raw.lstrip().startswith('#'):
            continue
        s = raw.rstrip()
        b = s.lstrip(' \t')
        p = s[:len(s) - len(b)]
        if ' ' in p and '\t' in p:
            raise Err('malformed syntax')
        w = len(p) * 4 if '\t' in p else len(p)
        out.append((w, b.rstrip(), l))
    return out


def _cls(t, ln):
    m = RX_SHOW.match(t)
    if m:
        r = int(m.group(1))
        a = m.group(2).strip()
        try:
            v = ast.literal_eval(a)
        except Exception:
            raise Err('malformed syntax')
        if not isinstance(v, str):
            raise Err('malformed syntax')
        return ('show', r, v, ln)

    if RX_SHOW2.match(t):
        raise Err('reserved space not specified')

    if RX_LE.match(t):
        return ('loop_end', ln)
    if RX_LX.match(t):
        raise Err('malformed loop header')

    m = RX_HANDLE.match(t)
    if m:
        return ('handle', int(m.group(1)), m.group(2) or None, ln)

    m = RX_MATH.match(t)
    if m:
        return ('math', m.group(1).strip(), ln)

    m = RX_MOD.match(t)
    if m:
        return ('modify', m.group(1).strip(), m.group(2), ln)

    m = RX_SDN.match(t)
    if m:
        return ('decl', m.group(1), 'reg', _sl(m.group(2)), ln)

    m = RX_SDA.match(t)
    if m:
        return ('decl', 'reg', 'reg', _sl(m.group(1)), ln)

    m = RX_MD.match(t)
    if m:
        return ('decl', m.group(1), 'variable', m.group(2), ln)

    m = RX_NDN.match(t)
    if m:
        return ('decl', m.group(2), 'variable', m.group(3), ln)

    m = RX_NDA.match(t)
    if m:
        return ('decl', m.group(1), 'variable', m.group(2), ln)

    if RX_BAD.match(t):
        raise Err("variable doesn't exist")
    raise Err('malformed syntax')


def _sl(raw):
    try:
        v = ast.literal_eval(raw.strip())
    except Exception:
        raise Err('malformed syntax')
    if not isinstance(v, str):
        raise Err('type mismatch')
    return v


def _pp(L):
    if not L:
        return []
    if L[0][0] != 0:
        raise Err('malformed syntax')
    n, i = _pb(L, 0, 0)
    if i != len(L):
        raise Err('malformed syntax')
    return n


def _pb(L, i, ind):
    ns = []
    while i < len(L):
        li, tx, ln = L[i]
        if li < ind:
            break
        if li > ind:
            raise Err('malformed syntax')
        if RX_IF.match(tx):
            nd, i = _pif(L, i, ind)
            ns.append(nd)
            continue
        if RX_LX.match(tx) and not RX_LE.match(tx):
            nd, i = _plp(L, i, ind)
            ns.append(nd)
            continue
        if RX_BIF.match(tx) or RX_EL.match(tx):
            raise Err('malformed syntax')
        ns.append(_cls(tx, ln))
        i += 1
    return ns, i


def _cd(ns):
    for n in ns:
        if n[0] == 'decl':
            return True
        if n[0] == 'loop' and _cd(n[2]):
            return True
    return False


def _pbd(L, i, pi, ad=False):
    if i >= len(L) or L[i][0] <= pi:
        raise Err('malformed syntax')
    ci = L[i][0]
    ns, i = _pb(L, i, ci)
    if not ad and _cd(ns):
        raise Err('malformed syntax')
    return ns, i


def _plp(L, i, ind):
    _, t, ln = L[i]
    if RX_LI.match(t):
        c = None
    else:
        m = RX_LC.match(t)
        if not m:
            raise Err('malformed loop header')
        c = _pc(m)
    i += 1
    b, i = _pbd(L, i, ind, True)
    return ('loop', c, b, ln), i


def _pif(L, i, ind):
    _, t, ln = L[i]
    c = _pc(RX_IF.match(t))
    i += 1
    b, i = _pbd(L, i, ind)
    br = [(c, b)]
    while (i < len(L) and L[i][0] == ind and RX_BIF.match(L[i][1])):
        m = RX_BIF.match(L[i][1])
        c = _pc(m)
        i += 1
        b, i = _pbd(L, i, ind)
        br.append((c, b))
    eb = []
    if i < len(L) and L[i][0] == ind and RX_EL.match(L[i][1]):
        i += 1
        eb, i = _pbd(L, i, ind)
    return ('if', br, eb, ln), i


def _iss(ns):
    i = 0
    while i < len(ns):
        n = ns[i]
        if n[0] == 'show':
            yield n
        elif n[0] == 'if':
            for _, b in n[1]:
                yield from _iss(b)
            yield from _iss(n[2])
        elif n[0] == 'loop':
            yield from _iss(n[2])
        i += 1


def _cb(ns):
    t = 0
    for _, r, x, _ in _iss(ns):
        if len(x) > r:
            raise Err('reserved space too small')
        t += r
        if t > MAXBUDGET:
            raise Err('Data too heavy')


def _v(ns, V, IL=False):
    for n in ns:
        k = n[0]
        if k == 'decl':
            _, nm, vt, val, _ = n
            if vt == 'variable':
                _cm(val, V)
                V[nm] = {'type': 'variable'}
            else:
                V[nm] = {'type': 'reg'}
        elif k == 'math':
            _cm(n[1], V)
        elif k == 'modify':
            _, e, nm, _ = n
            _cmt(nm, V)
            _cm(e, V)
        elif k == 'handle':
            _, _, nm, _ = n
            if nm is not None and nm not in V:
                raise Err("variable doesn't exist")
        elif k == 'if':
            for c, b in n[1]:
                _cc(c, V)
                _v(b, V, IL)
            _v(n[2], V, IL)
        elif k == 'loop':
            c, b = n[1], n[2]
            if c is not None:
                _cc(c, V)
            _v(b, V, True)
        elif k == 'loop_end':
            if not IL:
                raise Err('loop(end) used outside a loop')


def _x(ns, V, d=0):
    for n in ns:
        k = n[0]
        if k == 'show':
            emit(n[2])
        elif k == 'decl':
            _, nm, vt, val, _ = n
            if vt == 'variable':
                V[nm] = {'type': 'variable', 'value': _em(val, V)}
            else:
                V[nm] = {'type': 'reg', 'value': val}
        elif k == 'math':
            emit(fmt(_em(n[1], V)))
        elif k == 'modify':
            _, e, nm, _ = n
            _cmt(nm, V)
            V[nm]['value'] = _em(e, V)
        elif k == 'handle':
            _, lim, nm, _ = n
            if nm is not None and nm not in V:
                raise Err("variable doesn't exist")
            try:
                raw = input()
            except EOFError:
                raw = ''
            if len(raw) > lim:
                raw = raw[:lim]
            if nm is None:
                emit(raw)
            else:
                tg = V[nm]
                if tg['type'] == 'variable':
                    try:
                        if re.fullmatch(r'[+-]?\d+', raw.strip()):
                            tg['value'] = int(raw.strip())
                        else:
                            tg['value'] = float(raw.strip())
                    except ValueError:
                        raise Err('type mismatch')
                else:
                    tg['value'] = raw
        elif k == 'if':
            _, br, eb, _ = n
            for c, b in br:
                if _ec(c, V):
                    _x(b, V, d)
                    break
            else:
                _x(eb, V, d)
        elif k == 'loop':
            _, c, b, _ = n
            try:
                while c is None or _ec(c, V):
                    try:
                        _x(b, V, d + 1)
                    except LoopExit:
                        break
            except KeyboardInterrupt:
                if d > 0:
                    raise
        elif k == 'loop_end':
            raise LoopExit()


def _rs(src):
    L = _rl(src)
    p = _pp(L)
    _cb(p)
    _v(p, {})
    _x(p, {})


def main(a):
    if len(a) != 2:
        print('usage: python tinyf.py program.tify', file=sys.stderr)
        return 2

    p = a[1]
    if not p.endswith('.tify'):
        print('warning: tinyF programs use the .tify extension',
              file=sys.stderr)

    try:
        with open(p, 'r', encoding='utf-8') as f:
            src = f.read()
    except OSError as e:
        print('cannot read file: %s' % e, file=sys.stderr)
        return 2

    try:
        _rs(src)
    except Err as e:
        print(str(e), file=sys.stderr)
        return 1

    return 0


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except SystemExit:
        raise
    except BaseException:
        import traceback
        traceback.print_exc()
        sys.exit(-1)

  
