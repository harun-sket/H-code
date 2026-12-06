import shutil

# 1. Revert to the last known clean state
shutil.copy('hcode_compiler.py.bak7', 'hcode_compiler.py')

p = 'hcode_compiler.py'
with open(p, 'r') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # INJECT C RUNTIME FUNCTIONS
    if 'int net_listen(int port) {' in line and 'str_concat' not in ''.join(lines[max(0, i-20):i]):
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

    # PATCH THE PARSER 'len' BLOCK
    if "if prop == 'len':" in line and 'str' not in line:
        indent = len(line) - len(line.lstrip())
        sp = ' ' * indent
        new_lines.append(line)
        i += 1
        # Skip the old body (usually 1 line)
        while i < len(lines) and lines[i].strip() != '' and lines[i].startswith(sp + '    '):
            i += 1
        
        # Write the new str-aware body
        new_lines.append(f"{sp}    if n == 'str':\n")
        new_lines.append(f"{sp}        self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}        node = FuncCallNode('str_len', [s])\n")
        new_lines.append(f"{sp}    else:\n")
        new_lines.append(f"{sp}        node = ListLenNode(n)\n")
        new_lines.append(f"{sp}elif prop == 'char_at' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    node = FuncCallNode('str_char_at', [s, i])\n")
        new_lines.append(f"{sp}elif prop == 'concat' and n == 'str':\n")
        new_lines.append(f"{sp}    self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')\n")
        new_lines.append(f"{sp}    node = FuncCallNode('str_concat', [a, b])\n")
        continue

    # PATCH TYPE INFERENCE
    if "elif fn in ('net_recv','file_read','net_get'): t = 'char*'" in line:
        indent = len(line) - len(line.lstrip())
        sp = ' ' * indent
        new_lines.append(f"{sp}elif fn in ('str_concat',): t = 'char*'\n")
        new_lines.append(f"{sp}elif fn in ('str_len', 'str_char_at'): t = 'int'\n")
        new_lines.append(line)
        i += 1
        continue

    new_lines.append(line)
    i += 1

with open(p, 'w') as f:
    f.writelines(new_lines)

with open(p, 'r') as f:
    src = f.read()

print("Parser fixed   :", "FuncCallNode('str_len'" in src)
print("Types fixed    :", "fn in ('str_concat'" in src)
print("C runtime fixed:", "str_concat" in src)
