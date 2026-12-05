import re

# --- LEXER (Upgraded to use Token objects) ---
class Token:
    def __init__(self, type, value, line, col):
        self.type = type
        self.value = value
        self.line = line
        self.col = col
    def __repr__(self):
        return f"{self.type}({self.value})"

TOKEN_SPEC = [
    ('KEYWORD',  r'\b(func|let|var|asm|borrow|own|struct|methods|if|else|return|self)\b'),
    ('TYPE',     r'\b(Int|Float|String|Bool)\b'),
    ('ARROW',    r'->'),
    ('STAR',     r'\*'),
    ('AMP',      r'&'),
    ('ASSIGN',   r'='),
    ('PLUS',     r'\+'),
    ('MINUS',    r'-'),
    ('SLASH',    r'/'),
    ('COLON',    r':'),
    ('COMMA',    r','),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('NUMBER',   r'\d+(\.\d+)?'),
    ('STRING',   r'".*?"'),
    ('IDENT',    r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('NEWLINE',  r'\n'),
    ('SKIP',     r'[ \t]+'),
    ('MISMATCH', r'.'),
]
tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC)

def lex(code):
    line_num = 1
    line_start = 0
    for mo in re.finditer(tok_regex, code):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'NEWLINE':
            line_num += 1
            line_start = mo.end()
            continue
        elif kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            raise RuntimeError(f'[H-CODE ERROR] Illegal character "{value}" on line {line_num}')
        col = mo.start() - line_start
        yield Token(kind, value, line_num, col)

# ==========================================
# PARSER (The Brain)
# ==========================================
class ASTNode: pass

class NumberNode(ASTNode):
    def __init__(self, value): self.value = value
    def __repr__(self): return f"Num({self.value})"

class VarNode(ASTNode):
    def __init__(self, name): self.name = name
    def __repr__(self): return f"Var({self.name})"

class VarDeclNode(ASTNode):
    def __init__(self, keyword, name, expr):
        self.keyword = keyword
        self.name = name
        self.expr = expr
    def __repr__(self): return f"Decl({self.keyword} {self.name} = {self.expr})"

class BinOpNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
    def __repr__(self): return f"Op({self.left} {self.op} {self.right})"

class Parser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.pos = 0

    def current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def eat(self, token_type):
        token = self.current()
        if token and token.type == token_type:
            self.pos += 1
        else:
            raise RuntimeError(f'[PARSE ERROR] Expected {token_type}, got {token}')

    def parse(self):
        nodes = []
        while self.current():
            nodes.append(self.statement())
        return nodes

    def statement(self):
        token = self.current()
        if token.type == 'KEYWORD' and token.value in ('let', 'var'):
            return self.var_decl()
        return self.expr()

    def var_decl(self):
        kw = self.current().value
        self.eat('KEYWORD')
        name = self.current().value
        self.eat('IDENT')
        self.eat('ASSIGN')
        expr = self.expr()
        return VarDeclNode(kw, name, expr)

    def expr(self):
        node = self.term()
        while self.current() and self.current().type in ('PLUS', 'MINUS'):
            op = self.current().value
            self.eat(self.current().type)
            right = self.term()
            node = BinOpNode(node, op, right)
        return node

    def term(self):
        node = self.factor()
        while self.current() and self.current().type in ('STAR', 'SLASH'):
            op = self.current().value
            self.eat(self.current().type)
            right = self.factor()
            node = BinOpNode(node, op, right)
        return node

    def factor(self):
        token = self.current()
        if token.type == 'NUMBER':
            self.eat('NUMBER')
            val = float(token.value) if '.' in token.value else int(token.value)
            return NumberNode(val)
        elif token.type == 'IDENT':
            self.eat('IDENT')
            return VarNode(token.value)
        elif token.type == 'LPAREN':
            self.eat('LPAREN')
            node = self.expr()
            self.eat('RPAREN')
            return node
        raise RuntimeError(f'[PARSE ERROR] Unexpected token {token}')

# ==========================================
# TEST DRIVE: The Parser in Action!
# ==========================================
hcode_source = """
let health = 100
var damage = health * 2 + 50
"""

print("🧠 INITIALIZING H-CODE PARSER... 🧠\n")
tokens = lex(hcode_source)
parser = Parser(tokens)
ast = parser.parse()

print("--- ABSTRACT SYNTAX TREE (AST) ---")
for node in ast:
    print(node)
