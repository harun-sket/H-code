import shutil

# 1. Revert to clean state
shutil.copy('hcode_compiler.py.bak7', 'hcode_compiler.py')

p = 'hcode_compiler.py'
with open(p, 'r') as f:
    lines = f.readlines()

new_lines = []
injected_count = 0

for line in lines:
    # INJECT C RUNTIME
    if 'int net_listen(int port) {' in line and 'str_concat' not in ''.join(new_lines[-20:]):
        c_funcs = [
            "\n// H-CODE STRING PRIMITIVES\n",
            "int str_len(const char* s) { return s ? strlen(s) : 0; }\n",
            "int str_char_at(const char* s, int i) { return s ? (int)s[i] : 0; }\n",
            "char* str_concat(const char* a, const char* b) {\n",
            "    if (!a) a = \"\"; if (!b) b = \"\";\n",
            "    size_t la = strlen(a), lb = strlen(b);\n",
            "    char* res = (char*)malloc(la + lb + 1);\n",
            "    strcpy(res, a); strcpy(res + la, b);\n",
            "    return res;\n",
            "}\n"
        ]
        new_lines.extend(c_funcs)

    # INJECT STR METHODS INTO PARSER (happens twice: once in stmt(), once in factor())
    if "elif prop == 'get' and n == 'net':" in line:
        indent = len(line) - len(line.lstrip())
        sp = ' ' * indent
        new_lines.append(f"{sp}elif prop == 'len' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    node = FuncCallNode('str_len', [s])\n")
        new_lines.append(f"{sp}elif prop == 'char_at' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    node = FuncCallNode('str_char_at', [s, i])\n")
        new_lines.append(f"{sp}elif prop == 'concat' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    node = FuncCallNode('str_concat', [a, b])\n")
        injected_count += 1

    # FIX DECLNODE FOR str_concat
    if "if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get'):" in line:
        indent = len(line) - len(line.lstrip())
        sp = ' ' * indent
        new_lines.append(f"{sp}if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get', 'str_concat'):\n")
        # skip the old line
        continue

    # FIX TYPE INFERENCE
    if "elif fn in ('net_recv','file_read','net_get'): t = 'char*'" in line:
        indent = len(line) - len(line.lstrip())
        sp = ' ' * indent
        new_lines.append(f"{sp}elif fn in ('str_concat',): t = 'char*'\n")
        new_lines.append(f"{sp}elif fn in ('str_len', 'str_char_at'): t = 'int'\n")
        new_lines.append(line)
        continue

    new_lines.append(line)

with open(p, 'w') as f:
    f.writelines(new_lines)

with open(p, 'r') as f:
    src = f.read()

print(f"Parser injections: {injected_count} (should be 2)")
print("C runtime added    :", "str_concat" in src)
print("DeclNode fixed     :", "'str_concat'" in src)
print("Type inference     :", "fn in ('str_len'" in src)
