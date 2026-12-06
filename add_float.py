p = 'hcode_compiler.py'
src = open(p).read()

if '_collect_types' in src:
    print("already patched"); raise SystemExit

# --- 1. float array literals ---
L = src.split('\n')
done = False
for i, l in enumerate(L):
    if 'if isinstance(n.e, ArrayLiteralNode):' in l:
        L[i+1] = r'''            ct = 'double' if any(isinstance(e, NumNode) and isinstance(e.v, float) for e in n.e.elements) else 'int'
            return f"{ind}{ct} {n.n}[] = {{{', '.join([transpile(e, 0) for e in n.e.elements])}}};"'''
        done = True
        break
src = '\n'.join(L)

# --- 2. real type table from AST (two passes: funcs first, then vars) ---
PASS = r'''
func_ret = {}
var_type = {}

def _collect_funcs(nodes):
    for nd in nodes:
        if isinstance(nd, FuncDefNode):
            func_ret[nd.name] = nd.ret_type
        for a in ('body','else_body','catch_body'):
            b = getattr(nd, a, None)
            if isinstance(b, list): _collect_funcs(b)

def _collect_types(nodes):
    for nd in nodes:
        if isinstance(nd, DeclNode):
            x = nd.e; t = None
            if isinstance(x, StrNode): t = 'char*'
            elif isinstance(x, NumNode): t = 'double' if isinstance(x.v, float) else 'int'
            elif isinstance(x, ArrayLiteralNode):
                t = 'double*' if any(isinstance(e, NumNode) and isinstance(e.v, float) for e in x.elements) else 'int*'
            elif isinstance(x, (FileReadNode, NetGetNode, NetRecvNode)): t = 'char*'
            elif isinstance(x, (VectorOpNode, RAMLoadNode)): t = 'double'
            elif isinstance(x, FuncCallNode):
                fn = x.name.field if isinstance(x.name, StructAccessNode) else x.name
                rt = func_ret.get(fn)
                if rt: t = map_type(rt)
                elif fn in ('net_recv','file_read','net_get'): t = 'char*'
                elif fn in ('vec_dot','vec_magnitude','vec_similarity'): t = 'double'
            if t: var_type[nd.n] = t
        for a in ('body','else_body','catch_body'):
            b = getattr(nd, a, None)
            if isinstance(b, list): _collect_types(b)

_collect_funcs(ast)
_collect_types(ast)
'''
src = src.replace('_collect_strings(ast)', '_collect_strings(ast)\n' + PASS, 1)

# --- 3. print doubles with %f ---
FLOAT_PRINT = r'''        if isinstance(n.e, VarNode) and var_type.get(n.e.n) == 'double': return f'{ind}printf("%f\n", {inner});'
        if isinstance(n.e, FuncCallNode):
            _fn = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if func_ret.get(_fn) == 'Float' or _fn in ('vec_dot','vec_magnitude','vec_similarity'): return f'{ind}printf("%f\n", {inner});'
'''
# raw string above has single \n; file needs double. fix explicitly:
FLOAT_PRINT = FLOAT_PRINT.replace('\\n', '\\\\n')

src = src.replace('        inner = transpile(n.e, 0)\n',
                  '        inner = transpile(n.e, 0)\n' + FLOAT_PRINT, 1)

open(p,'w').write(src)
print("float array literals :", done)
print("type table           :", '_collect_types(ast)' in src)
print("float printf         :", 'var_type.get' in src)
