"""Reads and writes gzipped NBT without losing number or list types."""
import gzip, io, struct

class Num:
    tag = 0
class Byte(int, Num): tag = 1
class Short(int, Num): tag = 2
class Int(int, Num): tag = 3
class Long(int, Num): tag = 4
class Float(float, Num): tag = 5
class Double(float, Num): tag = 6
class List(list):
    tag = 9
    def __init__(self, it=(), elem=0):
        super().__init__(it); self.elem = elem
class Array(list):
    def __init__(self, it, tag):
        super().__init__(it); self.tag = tag

NUM = {1: ('b', Byte), 2: ('h', Short), 3: ('i', Int), 4: ('q', Long), 5: ('f', Float), 6: ('d', Double)}
ARR = {7: 'b', 11: 'i', 12: 'q'}

def tag_of(v):
    if hasattr(v, 'tag'): return v.tag
    if isinstance(v, bool): return 1
    if isinstance(v, int): return 3
    if isinstance(v, float): return 6
    if isinstance(v, str): return 8
    if isinstance(v, dict): return 10
    if isinstance(v, (list, tuple)): return 9
    raise TypeError(type(v))

def parse(b):
    f = io.BytesIO(b)
    u = lambda c: struct.unpack('>' + c, f.read(struct.calcsize('>' + c)))[0]
    s = lambda: f.read(u('H')).decode('utf8')
    def t(k):
        if k in NUM: return NUM[k][1](u(NUM[k][0]))
        if k in ARR: return Array([u(ARR[k]) for _ in range(u('i'))], k)
        if k == 8: return s()
        if k == 9:
            e = u('b'); n = u('i'); return List([t(e) for _ in range(n)], e)
        d = {}
        while (e := u('b')):
            n = s(); d[n] = t(e)
        return d
    k = u('b'); s()
    return t(k)

def dump(root):
    out = io.BytesIO()
    p = lambda c, v: out.write(struct.pack('>' + c, v))
    def s(v):
        e = v.encode('utf8'); p('H', len(e)); out.write(e)
    def w(v, k):
        if k in NUM: p(NUM[k][0], v)
        elif k in ARR:
            p('i', len(v))
            for x in v: p(ARR[k], x)
        elif k == 8: s(v)
        elif k == 9:
            e = tag_of(v[0]) if v else getattr(v, 'elem', 0)
            p('b', e); p('i', len(v))
            for x in v:
                if tag_of(x) != e: raise TypeError('mixed list')
                w(x, e)
        else:
            for n, x in v.items():
                e = tag_of(x); p('b', e); s(n); w(x, e)
            p('b', 0)
    p('b', 10); s(''); w(root, 10)
    return out.getvalue()

def load(path):
    b = open(path, 'rb').read()
    return parse(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)

def save(path, root):
    open(path, 'wb').write(gzip.compress(dump(root), 9, mtime=0))
