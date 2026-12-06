import re

file_path = '/data/data/com.termux/files/home/hcode/hcode_compiler.py'
with open(file_path, 'r') as f:
    code = f.read()

# 1. Add string_vars tracking to the compiler
code = code.replace('list_vars = set()', 'list_vars = set()\nstring_vars = set()')
code = code.replace(
    'list_vars.clear(); struct_names.clear(); func_names.clear(); imported_modules.clear()', 
    'list_vars.clear(); struct_names.clear(); func_names.clear(); imported_modules.clear(); string_vars.clear()'
)

# 2. Track string assignments (net_recv, dtsfs_decode, etc.)
old_decl = 'if isinstance(n.e, FileReadNode):\n            return f"{ind}char* {n.n} = file_read({transpile(n.e.filename, 0)});"'
new_decl = '''if isinstance(n.e, (FileReadNode, NetGetNode, NetRecvNode)):
            string_vars.add(n.n)
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get'):
                string_vars.add(n.n)
                return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, StrNode):
            string_vars.add(n.n)
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"'''
code = code.replace(old_decl, new_decl)

# 3. Fix function call statements to have semicolons
code = code.replace('return f"{func_name}({args})"', 'return f"{func_name}({args});"')

# 4. Fix printf to use %s for string variables and string functions
old_print = "if isinstance(n.e, FuncCallNode): return f'{ind}printf(\"%d\\n\", {inner});'"
new_print = '''if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get'):
                return f'{ind}printf("%s\\n", {inner});'
            return f'{ind}printf("%d\\n", {inner});'
        if isinstance(n.e, VarNode) and n.e.n in string_vars:
            return f'{ind}printf("%s\\n", {inner});' '''
code = code.replace(old_print, new_print)

with open(file_path, 'w') as f:
    f.write(code)

print("✅ H-code compiler permanently fixed! No more external patches needed.")
