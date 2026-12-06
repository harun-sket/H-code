import re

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

# 2. Fix Parser: Replace generic 'len' with str-aware 'len'
# This regex matches the exact block in both stmt() and factor()
old_len_block = r"if prop == 'len':\s*\n\s*node = ListLenNode\(n\)"
new_len_block = """if prop == 'len':
                    if n == 'str':
                        self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')
                        node = FuncCallNode('str_len', [s])
                    else:
                        node = ListLenNode(n)
                elif prop == 'char_at' and n == 'str':
                    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')
                    node = FuncCallNode('str_char_at', [s, i])
                elif prop == 'concat' and n == 'str':
                    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')
                    node = FuncCallNode('str_concat', [a, b])"""

src = re.sub(old_len_block, new_len_block, src)

# 3. Fix Type Inference for string functions
if "fn in ('str_concat'" not in src:
    old_type = "elif fn in ('net_recv','file_read','net_get'): t = 'char*'"
    new_type = """elif fn in ('str_concat',): t = 'char*'
                elif fn in ('net_recv','file_read','net_get'): t = 'char*'
                elif fn in ('str_len', 'str_char_at'): t = 'int'"""
    src = src.replace(old_type, new_type)

with open(p, 'w') as f:
    f.write(src)

print("Parser fixed:", "FuncCallNode('str_len'" in src)
print("Types fixed:", "fn in ('str_concat'" in src)
