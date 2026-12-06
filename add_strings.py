p = 'hcode_compiler.py'
with open(p, 'r') as f:
    src = f.read()

if 'str_concat' in src:
    print("already patched"); raise SystemExit

# 1. Add C functions to the runtime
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

# 2. Add transpilation rules for str.* methods
# We'll hook into the existing dot-method parser
old_dot = "elif prop == 'get' and n == 'net':"
new_dot = """elif prop == 'len' and n == 'str':
                    self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')
                    return FuncCallNode('str_len', [s])
                elif prop == 'char_at' and n == 'str':
                    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')
                    return FuncCallNode('str_char_at', [s, i])
                elif prop == 'concat' and n == 'str':
                    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')
                    return FuncCallNode('str_concat', [a, b])
                elif prop == 'get' and n == 'net':"""
src = src.replace(old_dot, new_dot)

# 3. Fix the second occurrence in factor()
src = src.replace(new_dot, new_dot, 1) # just in case, but we need to replace the second one too
# Actually, let's just do a global replace since the text is identical
src = src.replace(old_dot, new_dot)

with open(p, 'w') as f:
    f.write(src)

print("✅ String primitives added to C runtime and parser")
