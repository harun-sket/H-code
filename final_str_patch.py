import shutil, re

# 1. Revert to clean state
shutil.copy('hcode_compiler.py.bak7', 'hcode_compiler.py')

p = 'hcode_compiler.py'
with open(p, 'r') as f:
    src = f.read()

# 2. Add C runtime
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

# 3. Fix _handle_dot_method: Replace generic 'len' with str-aware handlers
pattern = re.compile(r"(\s*)if prop == 'len':\s*\n\s*node = ListLenNode\(n\)")
match = pattern.search(src)
if match:
    indent = match.group(1)
    replacement = f"""{indent}if prop == 'len' and n == 'str':
{indent}    self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')
{indent}    node = FuncCallNode('str_len', [s])
{indent}elif prop == 'len':
{indent}    node = ListLenNode(n)
{indent}elif prop == 'char_at' and n == 'str':
{indent}    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')
{indent}    node = FuncCallNode('str_char_at', [s, i])
{indent}elif prop == 'concat' and n == 'str':
{indent}    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')
{indent}    node = FuncCallNode('str_concat', [a, b])"""
    src = pattern.sub(replacement, src)
    print("Parser fixed: True")
else:
    print("Parser fixed: False (pattern not found)")

# 4. Fix DeclNode for str_concat
src = src.replace(
    "if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get'):",
    "if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get', 'str_concat'):"
)

# 5. Fix Type Inference
src = src.replace(
    "elif fn in ('net_recv','file_read','net_get'): t = 'char*'",
    "elif fn in ('str_concat',): t = 'char*'\n                elif fn in ('str_len', 'str_char_at'): t = 'int'\n                elif fn in ('net_recv','file_read','net_get'): t = 'char*'"
)

with open(p, 'w') as f:
    f.write(src)

print("C runtime added:", "str_concat" in src)
print("DeclNode fixed:", "'str_concat'" in src)
print("Type inference fixed:", "fn in ('str_len'" in src)
