p = 'hcode_compiler.py'
with open(p, 'r') as f:
    src = f.read()

# 1. Add keywords to TOKEN_SPEC
src = src.replace(
    r"r'\b(func|let|var|borrow|own|struct|methods|if|else|return|self|print|for|in|while|break|continue|list|vector|ram|import|try|catch|throw)\b'",
    r"r'\b(func|let|var|borrow|own|struct|methods|if|else|return|self|print|for|in|while|break|continue|list|vector|ram|import|try|catch|throw|and|or|not)\b'"
)

# 2. Add AST Nodes
nodes = """
class LogicalOpNode(ASTNode):
    def __init__(self, l, op, r): self.l, self.op, self.r = l, op, r
class NotNode(ASTNode):
    def __init__(self, expr): self.expr = expr
"""
src = src.replace('class BinOpNode(ASTNode):', nodes + '\nclass BinOpNode(ASTNode):')

# 3. Add Parser Methods (or_expr, and_expr)
methods = """
    def or_expr(self):
        node = self.and_expr()
        while self.cur() and self.cur().type == 'KEYWORD' and self.cur().value == 'or':
            self.eat('KEYWORD')
            node = LogicalOpNode(node, '||', self.and_expr())
        return node

    def and_expr(self):
        node = self.comparison()
        while self.cur() and self.cur().type == 'KEYWORD' and self.cur().value == 'and':
            self.eat('KEYWORD')
            node = LogicalOpNode(node, '&&', self.comparison())
        return node
"""
src = src.replace('    def comparison(self):', methods + '\n    def comparison(self):')

# 4. Update factor() to handle 'not'
not_check = """        if t.type == 'KEYWORD' and t.value == 'not':
            self.eat('KEYWORD')
            return NotNode(self.factor())
"""
src = src.replace("        if t.type == 'AMP':", not_check + "        if t.type == 'AMP':")

# 5. Update control flow to use or_expr (so `if a == 1 or b == 2:` works)
src = src.replace('cond = self.comparison()', 'cond = self.or_expr()')
src = src.replace('iter = self.comparison()', 'iter = self.or_expr()')

# 6. Add Transpiler rules
transpile_rules = """    if isinstance(n, LogicalOpNode):
        return f"({transpile(n.l, 0)} {n.op} {transpile(n.r, 0)})"
    if isinstance(n, NotNode):
        return f"(!{transpile(n.expr, 0)})"
"""
src = src.replace('    if isinstance(n, BinOpNode):', transpile_rules + '    if isinstance(n, BinOpNode):')

with open(p, 'w') as f:
    f.write(src)

print("Keywords added:", 'and|or|not' in src)
print("Nodes added:", 'LogicalOpNode' in src)
print("Parser methods:", 'def or_expr' in src)
print("Transpiler rules:", '(!{transpile' in src)
