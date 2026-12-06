p = 'hcode_compiler.py'
src = open(p).read()

# 1. FuncCallNode is an EXPRESSION -> no semicolon
src = src.replace(
    'return f"{func_name}({args});"',
    'return f"{func_name}({args})"'
)

# 2. Add a statement-emitter that appends ';' only for expression-statements
helper = '''
def transpile_stmt(n, indent=1):
    out = transpile(n, indent)
    if isinstance(n, (FuncCallNode, NetSendNode)):
        if not out.rstrip().endswith(';'):
            out = out + ';'
    return out
'''
if 'def transpile_stmt' not in src:
    # insert right after the transpile function ends (before load_stdlib)
    anchor = 'def load_stdlib(module_name):'
    src = src.replace(anchor, helper + '\n' + anchor, 1)

# 3. Use transpile_stmt for all statement-body emissions
src = src.replace('[transpile(s, 1) for s in n.body]',
                  '[transpile_stmt(s, 1) for s in n.body]')
src = src.replace('[transpile(s, indent + 1) for s in n.body]',
                  '[transpile_stmt(s, indent + 1) for s in n.body]')
src = src.replace('[transpile(s, indent + 1) for s in n.else_body]',
                  '[transpile_stmt(s, indent + 1) for s in n.else_body]')
src = src.replace('[transpile(s, indent + 1) for s in n.catch_body]',
                  '[transpile_stmt(s, indent + 1) for s in n.catch_body]')
src = src.replace('c_code += transpile(node) + "\\n"',
                  'c_code += transpile_stmt(node) + "\\n"')

open(p, 'w').write(src)
print("FuncCallNode expression fix :", 'return f"{func_name}({args})"' in src)
print("transpile_stmt added        :", 'def transpile_stmt' in src)
print("body emissions updated      :", src.count('transpile_stmt(s,'))
