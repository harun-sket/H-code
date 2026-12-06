p = 'hcode_compiler.py'
with open(p, 'r') as f:
    src = f.read()

# 1. Add C runtime functions
if 'str_concat' not in src:
    c_funcs = r'''
// H-CODE STRING PRIMITIVES
int str_len(const char* s) { return s ? strlen(s) : 0; }
int str_char_at(const char* s, int i) { return s ? (int)s[i] : 0; }
char* str_concat(const char* a, const char* b) {
    if (!a) a = ""; if (!b) b = "";
    size_t la = strlen(a), lb = strlen(b);
    char* res = (char*)malloc(la + lb + 1);
    strcpy(res, a); strcpy(res + la, b);
    return res;
}
'''
    src = src.replace('int net_listen(int port) {', c_funcs + '\nint net_listen(int port) {')

# 2. Fix parser: Add str methods to the dot-method handler
# Find the block that handles dot methods and add str methods
old_dot_block = """elif prop == 'get' and n == 'net':
                    self.eat('LPAREN'); url = self.expr(); self.eat('RPAREN')
                    node = NetGetNode(url)"""

new_dot_block = """elif prop == 'len' and n == 'str':
                    self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')
                    node = FuncCallNode('str_len', [s])
                elif prop == 'char_at' and n == 'str':
                    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')
                    node = FuncCallNode('str_char_at', [s, i])
                elif prop == 'concat' and n == 'str':
                    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')
                    node = FuncCallNode('str_concat', [a, b])
                elif prop == 'get' and n == 'net':
                    self.eat('LPAREN'); url = self.expr(); self.eat('RPAREN')
                    node = NetGetNode(url)"""

src = src.replace(old_dot_block, new_dot_block)

# 3. Fix transpiler: Handle str functions in FuncCallNode
# Find the FuncCallNode transpile block and ensure it works
old_func_call = """if isinstance(n, FuncCallNode):
        func_name = n.name.field if isinstance(n.name, StructAccessNode) else n.name
        args = ", ".join([transpile(a, 0) for a in n.args])
        return f"{func_name}({args})" """

new_func_call = """if isinstance(n, FuncCallNode):
        func_name = n.name.field if isinstance(n.name, StructAccessNode) else n.name
        args = ", ".join([transpile(a, 0) for a in n.args])
        return f"{func_name}({args})" """

# Just ensure it exists
if 'if isinstance(n, FuncCallNode):' not in src:
    src = src.replace('if isinstance(n, ReturnNode):', 'if isinstance(n, FuncCallNode):\n        func_name = n.name.field if isinstance(n.name, StructAccessNode) else n.name\n        args = ", ".join([transpile(a, 0) for a in n.args])\n        return f"{func_name}({args})"\n    if isinstance(n, ReturnNode):')

# 4. Fix DeclNode: Handle str_concat
old_decl = """if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get'):
                string_vars.add(n.n)
                return f"{ind}char* {n.n} = {transpile(n.e, 0)};" """

new_decl = """if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get', 'str_concat'):
                string_vars.add(n.n)
                return f"{ind}char* {n.n} = {transpile(n.e, 0)};" """

src = src.replace(old_decl, new_decl)

# 5. Fix type inference for str functions
old_type = """elif fn in ('net_recv','file_read','net_get'): t = 'char*'"""
new_type = """elif fn in ('str_concat',): t = 'char*'
                elif fn in ('str_len', 'str_char_at'): t = 'int'
                elif fn in ('net_recv','file_read','net_get'): t = 'char*'"""

src = src.replace(old_type, new_type)

with open(p, 'w') as f:
    f.write(src)

print("C runtime added:", "str_concat" in src)
print("Parser fixed:", "FuncCallNode('str_len'" in src)
print("DeclNode fixed:", "'str_concat'" in src)
print("Type inference fixed:", "fn in ('str_len'" in src)
