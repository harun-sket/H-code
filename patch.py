p = 'hcode_compiler.py'
L = open(p).read().split('\n')

# FIX 1: NetSendNode is a statement -> needs ';'
f1 = 0
for i, l in enumerate(L):
    if 'NetSendNode)' in l and 'net_send(' in l and '})"' in l:
        L[i] = l.replace('})"', '});"'); f1 += 1

# FIX 2: string variable registry
if 'string_vars = set()' not in '\n'.join(L):
    for i, l in enumerate(L):
        if l.strip() == 'list_vars = set()':
            L.insert(i + 1, 'string_vars = set()'); break

# FIX 3: printf %s for string vars (insert before final %d fallback)
s = next(i for i, l in enumerate(L) if 'if isinstance(n, PrintNode):' in l)
e = next(i for i, l in enumerate(L) if i > s and 'if isinstance(n, ForNode):' in l)
if 'n.e.n in string_vars' not in '\n'.join(L[s:e]):
    last = max(i for i in range(s, e) if 'printf("%d' in L[i])
    L.insert(last, r'''        if isinstance(n.e, VarNode) and n.e.n in string_vars: return f'{ind}printf("%s\\n", {inner});' '''.rstrip())

src = '\n'.join(L)

# FIX 4: walk AST to register string vars before codegen
if '_collect_strings(ast)' not in src:
    a = 'ast = Parser(lex(hcode_source)).parse()'
    k = src.index(a) + len(a)
    src = src[:k] + '''

def _collect_strings(nodes):
    for nd in nodes:
        if isinstance(nd, DeclNode):
            x = nd.e
            if isinstance(x, (StrNode, FileReadNode, NetGetNode, NetRecvNode)):
                string_vars.add(nd.n)
            elif isinstance(x, FuncCallNode):
                fn = x.name.field if isinstance(x.name, StructAccessNode) else x.name
                if fn in ('dtsfs_encode','dtsfs_decode','dtsfs_encrypt','dtsfs_decrypt','net_recv','file_read','net_get'):
                    string_vars.add(nd.n)
        for at in ('body','else_body','catch_body'):
            b = getattr(nd, at, None)
            if isinstance(b, list):
                _collect_strings(b)

string_vars.clear()
_collect_strings(ast)
''' + src[k:]

open(p, 'w').write(src)
print("net_send semicolon fixes :", f1)
print("string_vars registry     :", 'string_vars = set()' in src)
print("printf %s guard          :", 'n.e.n in string_vars' in src)
print("AST string collector     :", '_collect_strings(ast)' in src)
