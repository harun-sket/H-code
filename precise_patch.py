p = 'hcode_compiler.py'
with open(p, 'r') as f:
    lines = f.readlines()

# Show what's at lines 253-254 (0-indexed: 252-253)
print("Before patch:")
print(f"  Line 253: {lines[252].rstrip()}")
print(f"  Line 254: {lines[253].rstrip()}")

# Replace lines 253-254 with str-aware handlers
new_block = [
    "        elif prop == 'len' and n == 'str':\n",
    "            self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')\n",
    "            return FuncCallNode('str_len', [s])\n",
    "        elif prop == 'len':\n",
    "            return ListLenNode(n)\n",
    "        elif prop == 'char_at' and n == 'str':\n",
    "            self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')\n",
    "            return FuncCallNode('str_char_at', [s, i])\n",
    "        elif prop == 'concat' and n == 'str':\n",
    "            self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')\n",
    "            return FuncCallNode('str_concat', [a, b])\n",
]

lines[252:254] = new_block

with open(p, 'w') as f:
    f.writelines(lines)

print("\nAfter patch:")
print(f"  Line 253: {lines[252].rstrip()}")
print(f"  Line 254: {lines[253].rstrip()}")
print(f"  Line 255: {lines[254].rstrip()}")

with open(p, 'r') as f:
    src = f.read()
print("\nVerification:")
print("  str_len handler:", "FuncCallNode('str_len'" in src)
print("  str_char_at handler:", "FuncCallNode('str_char_at'" in src)
print("  str_concat handler:", "FuncCallNode('str_concat'" in src)
