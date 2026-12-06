p = 'hcode_compiler.py'
with open(p, 'r') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    # Dynamically match indentation for both parser locations (stmt and factor)
    if "elif prop == 'get' and n == 'net':" in line:
        indent = len(line) - len(line.lstrip())
        sp = ' ' * indent
        new_lines.append(f"{sp}elif prop == 'len' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    return FuncCallNode('str_len', [s])\n")
        new_lines.append(f"{sp}elif prop == 'char_at' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    return FuncCallNode('str_char_at', [s, i])\n")
        new_lines.append(f"{sp}elif prop == 'concat' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    return FuncCallNode('str_concat', [a, b])\n")
    new_lines.append(line)

src = ''.join(new_lines)

# Add C runtime functions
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

with open(p, 'w') as f:
    f.write(src)
print("✅ String primitives patched cleanly with perfect indentation")
