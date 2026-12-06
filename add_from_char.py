p = 'hcode_compiler.py'
with open(p, 'r') as f:
    src = f.read()

# 1. Add C runtime function
if 'str_from_char' not in src:
    c_func = r'''
char* str_from_char(int c) {
    char* buf = (char*)malloc(2);
    buf[0] = (char)c;
    buf[1] = '\0';
    return buf;
}
'''
    src = src.replace('int str_len(const char* s)', c_func + '\nint str_len(const char* s)')

# 2. Add parser rule in _handle_dot_method
if "FuncCallNode('str_concat'" in src:
    src = src.replace(
        "elif prop == 'concat' and n == 'str':",
        """elif prop == 'from_char' and n == 'str':
                    self.eat('LPAREN'); c = self.expr(); self.eat('RPAREN')
                    return FuncCallNode('str_from_char', [c])
                elif prop == 'concat' and n == 'str':"""
    )

# 3. Add to DeclNode string tracking
src = src.replace(
    "'str_concat'):",
    "'str_concat', 'str_from_char'):"
)

# 4. Add to type inference
src = src.replace(
    "elif fn in ('str_concat',): t = 'char*'",
    "elif fn in ('str_concat', 'str_from_char'): t = 'char*'"
)

with open(p, 'w') as f:
    f.write(src)

print("C runtime:", "str_from_char" in src)
print("Parser:", "FuncCallNode('str_from_char'" in src)
print("DeclNode:", "'str_from_char'" in src)
print("Types:", "fn in ('str_concat', 'str_from_char')" in src)
