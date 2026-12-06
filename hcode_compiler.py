import re, os, sys, math

class Token:
    def __init__(self, type, value, line, col):
        self.type, self.value, self.line, self.col = type, value, line, col
    def __repr__(self):
        return f"Token({self.type}, '{self.value}', line {self.line})"

TOKEN_SPEC = [
    ('COMMENT', r'//[^\n]*'),
    ('KEYWORD', r'\b(func|let|var|borrow|own|struct|methods|if|else|return|self|print|for|in|while|break|continue|list|vector|ram|import|try|catch|throw|and|or|not)\b'),
    ('ASM', r'\basm\b'),
    ('TYPE', r'\b(Int|Float|String|Bool)\b(\[\])?'),
    ('DOTDOT', r'\.\.'), ('ARROW', r'->'), ('GTE', r'>='), ('LTE', r'<='), ('EQ', r'=='), ('NEQ', r'!='),
    ('GT', r'>'), ('LT', r'<'), ('DOT', r'\.'),
    ('STAR', r'\*'), ('AMP', r'&'), ('ASSIGN', r'='),
    ('PLUS', r'\+'), ('MINUS', r'-'), ('SLASH', r'/'), ('COLON', r':'),
    ('COMMA', r','), ('LPAREN', r'\('), ('RPAREN', r'\)'),
    ('LBRACKET', r'\['), ('RBRACKET', r'\]'),
    ('NUMBER', r'\d+(\.\d+)?'), ('STRING', r'".*?"'),
    ('IDENT', r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('SKIP', r'[ \t]+'), ('MISMATCH', r'.')
]
tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC)

def lex(code):
    lines = code.split('\n')
    tokens = []
    indent_stack = [0]
    for line_idx, line in enumerate(lines):
        line_num = line_idx + 1
        temp = line.lstrip(' \t')
        if not temp or temp.startswith('//'): continue
        indent = len(line) - len(temp)
        if indent > indent_stack[-1]:
            tokens.append(Token('INDENT', '', line_num, 0))
            indent_stack.append(indent)
        elif indent < indent_stack[-1]:
            while indent < indent_stack[-1]:
                tokens.append(Token('DEDENT', '', line_num, 0))
                indent_stack.pop()
        for mo in re.finditer(tok_regex, temp):
            kind, value = mo.lastgroup, mo.group()
            if kind in ('SKIP', 'COMMENT'): continue
            if kind == 'MISMATCH': raise RuntimeError(f'[H-CODE ERROR] Illegal char "{value}" on line {line_num}')
            tokens.append(Token(kind, value, line_num, mo.start()))
        tokens.append(Token('NEWLINE', '\n', line_num, len(temp)))
    while len(indent_stack) > 1:
        tokens.append(Token('DEDENT', '', line_num, 0))
        indent_stack.pop()
    return iter(tokens)

def map_type(t):
    if t == 'Int[]': return 'int*'
    if t == 'Float[]': return 'double*'
    if t == 'String[]': return 'char**'
    if t == 'Bool[]': return 'int*'
    if t == 'Int': return 'int'
    if t == 'Float': return 'double'
    if t == 'String': return 'char*'
    if t == 'Bool': return 'int'
    if t == 'void': return 'void'
    return t

class ASTNode: pass
class NumNode(ASTNode):
    def __init__(self, v): self.v = v
class StrNode(ASTNode):
    def __init__(self, v): self.v = v
class VarNode(ASTNode):
    def __init__(self, n): self.n = n
class DeclNode(ASTNode):
    def __init__(self, kw, n, e): self.kw, self.n, self.e = kw, n, e
class AssignNode(ASTNode):
    def __init__(self, n, e): self.n, self.e = n, e
class DerefAssignNode(ASTNode):
    def __init__(self, n, e): self.n, self.e = n, e
class AddrNode(ASTNode):
    def __init__(self, n): self.n = n
class DerefNode(ASTNode):
    def __init__(self, n): self.n = n

class LogicalOpNode(ASTNode):
    def __init__(self, l, op, r): self.l, self.op, self.r = l, op, r
class NotNode(ASTNode):
    def __init__(self, expr): self.expr = expr

class BinOpNode(ASTNode):
    def __init__(self, l, op, r): self.l, self.op, self.r = l, op, r
class AsmNode(ASTNode):
    def __init__(self, c): self.c = c
class PrintNode(ASTNode):
    def __init__(self, e): self.e = e
class ArrayLiteralNode(ASTNode):
    def __init__(self, elements): self.elements = elements
class ArrayAccessNode(ASTNode):
    def __init__(self, name, idx): self.name, self.idx = name, idx
class ArrayAssignNode(ASTNode):
    def __init__(self, name, idx, val): self.name, self.idx, self.val = name, idx, val
class RangeNode(ASTNode):
    def __init__(self, start, end): self.start, self.end = start, end
class ForNode(ASTNode):
    def __init__(self, var, iter, body): self.var, self.iter, self.body = var, iter, body
class WhileNode(ASTNode):
    def __init__(self, cond, body): self.cond, self.body = cond, body
class BreakNode(ASTNode): pass
class ContinueNode(ASTNode): pass
class ListCreateNode(ASTNode): pass
class ListPushNode(ASTNode):
    def __init__(self, name, val): self.name, self.val = name, val
class ListLenNode(ASTNode):
    def __init__(self, name): self.name = name
class VectorCreateNode(ASTNode):
    def __init__(self, elements): self.elements = elements
class VectorOpNode(ASTNode):
    def __init__(self, name, op, arg=None): self.name, self.op, self.arg = name, op, arg
class RAMCreateNode(ASTNode):
    def __init__(self, slots): self.slots = slots
class RAMStoreNode(ASTNode):
    def __init__(self, name, idx, v1, v2, v3): self.name, self.idx, self.v1, self.v2, self.v3 = name, idx, v1, v2, v3
class RAMLoadNode(ASTNode):
    def __init__(self, name, idx, dim): self.name, self.idx, self.dim = name, idx, dim
class FuncDefNode(ASTNode):
    def __init__(self, name, params, ret_type, body): self.name, self.params, self.ret_type, self.body = name, params, ret_type, body
class FuncCallNode(ASTNode):
    def __init__(self, name, args): self.name, self.args = name, args
class ReturnNode(ASTNode):
    def __init__(self, expr): self.expr = expr
class StructDefNode(ASTNode):
    def __init__(self, name, fields): self.name, self.fields = name, fields
class StructCreateNode(ASTNode):
    def __init__(self, name): self.name = name
class StructAccessNode(ASTNode):
    def __init__(self, obj, field): self.obj, self.field = obj, field
class StructAssignNode(ASTNode):
    def __init__(self, obj, field, val): self.obj, self.field, self.val = obj, field, val
class IfNode(ASTNode):
    def __init__(self, cond, body, else_body=None): self.cond, self.body, self.else_body = cond, body, else_body
class FileReadNode(ASTNode):
    def __init__(self, filename): self.filename = filename
class FileWriteNode(ASTNode):
    def __init__(self, filename, content): self.filename, self.content = filename, content
class ImportNode(ASTNode):
    def __init__(self, module): self.module = module
class TryNode(ASTNode):
    def __init__(self, body, catch_var, catch_body):
        self.body, self.catch_var, self.catch_body = body, catch_var, catch_body
class ThrowNode(ASTNode):
    def __init__(self, expr): self.expr = expr
class NetGetNode(ASTNode):
    def __init__(self, url): self.url = url

# NEW: DTSFS Raw Socket Nodes
class NetListenNode(ASTNode):
    def __init__(self, port): self.port = port
class NetAcceptNode(ASTNode):
    def __init__(self, server): self.server = server
class NetConnectNode(ASTNode):
    def __init__(self, host, port): self.host, self.port = host, port
class NetSendNode(ASTNode):
    def __init__(self, sock, data): self.sock, self.data = sock, data
class NetRecvNode(ASTNode):
    def __init__(self, sock): self.sock = sock
class NetCloseNode(ASTNode):
    def __init__(self, sock): self.sock = sock

class GfxInitNode(ASTNode): pass
class GfxClearNode(ASTNode):
    def __init__(self, r, g, b): self.r, self.g, self.b = r, g, b
class GfxPresentNode(ASTNode): pass
class GfxQuitNode(ASTNode): pass

struct_names = set()
func_names = set()
imported_modules = set()

class Parser:
    def __init__(self, tokens): self.tokens, self.pos = list(tokens), 0
    def cur(self): return self.tokens[self.pos] if self.pos < len(self.tokens) else None
    def peek(self, offset=1): return self.tokens[self.pos + offset] if self.pos + offset < len(self.tokens) else None
    def eat(self, t):
        if self.cur() and self.cur().type == t: self.pos += 1
        else: raise RuntimeError(f'[PARSE ERROR] Expected {t}, got {self.cur()}')
    def parse(self):
        nodes = []
        while self.cur():
            if self.cur().type == 'NEWLINE':
                self.pos += 1
                continue
            nodes.append(self.stmt())
        return nodes
    def stmt(self):
        t = self.cur()
        if not t: return None
        if t.type == 'STAR' and self.peek() and self.peek().type == 'IDENT':
            next_next = self.peek(2)
            if next_next and next_next.type == 'ASSIGN':
                self.eat('STAR'); n = self.cur().value; self.eat('IDENT'); self.eat('ASSIGN')
                return DerefAssignNode(n, self.expr())
        if t.type == 'KEYWORD':
            if t.value in ('let', 'var'): return self.decl()
            if t.value == 'print': return self.print_stmt()
            if t.value == 'for': return self.for_stmt()
            if t.value == 'while': return self.while_stmt()
            if t.value == 'if': return self.if_stmt()
            if t.value == 'try': return self.try_stmt()
            if t.value == 'throw': self.eat('KEYWORD'); return ThrowNode(self.expr())
            if t.value == 'break': self.eat('KEYWORD'); return BreakNode()
            if t.value == 'continue': self.eat('KEYWORD'); return ContinueNode()
            if t.value == 'return': self.eat('KEYWORD'); return ReturnNode(self.expr())
            if t.value == 'func': return self.func_def()
            if t.value == 'struct': return self.struct_def()
            if t.value == 'import': return self.import_stmt()
        elif t.type == 'ASM':
            return self.asm()
        elif t.type == 'IDENT':
            n = t.value; self.eat('IDENT')
            if self.cur() and self.cur().type == 'DOT':
                self.eat('DOT')
                prop = self.cur().value; self.eat('IDENT')
                node = self._handle_dot_method(n, prop)
                if self.cur() and self.cur().type == 'LPAREN':
                    self.eat('LPAREN')
                    args = []
                    if self.cur() and self.cur().type != 'RPAREN':
                        args.append(self.expr())
                        while self.cur() and self.cur().type == 'COMMA':
                            self.eat('COMMA'); args.append(self.expr())
                    self.eat('RPAREN')
                    return FuncCallNode(node, args)
                return node
            if self.cur() and self.cur().type == 'LPAREN':
                if n in struct_names:
                    self.eat('LPAREN'); self.eat('RPAREN')
                    return StructCreateNode(n)
                self.eat('LPAREN')
                args = []
                if self.cur() and self.cur().type != 'RPAREN':
                    args.append(self.expr())
                    while self.cur() and self.cur().type == 'COMMA':
                        self.eat('COMMA'); args.append(self.expr())
                self.eat('RPAREN')
                return FuncCallNode(n, args)
            if self.cur() and self.cur().type == 'LBRACKET':
                self.eat('LBRACKET'); idx = self.expr(); self.eat('RBRACKET')
                if self.cur() and self.cur().type == 'ASSIGN':
                    self.eat('ASSIGN'); return ArrayAssignNode(n, idx, self.expr())
                else:
                    return ArrayAccessNode(n, idx)
            if self.cur() and self.cur().type == 'ASSIGN':
                self.eat('ASSIGN'); return AssignNode(n, self.expr())
            else:
                return VarNode(n)
        return self.expr()
    def _handle_dot_method(self, n, prop):
        if prop == 'push':
            self.eat('LPAREN'); val = self.expr(); self.eat('RPAREN')
            return ListPushNode(n, val)
        elif prop == 'len' and n == 'str':
            self.eat('LPAREN'); s = self.expr(); self.eat('RPAREN')
            return FuncCallNode('str_len', [s])
        elif prop == 'len':
            return ListLenNode(n)
        elif prop == 'char_at' and n == 'str':
            self.eat('LPAREN'); s = self.expr(); self.eat('COMMA'); i = self.expr(); self.eat('RPAREN')
            return FuncCallNode('str_char_at', [s, i])
        elif prop == 'from_char' and n == 'str':
                    self.eat('LPAREN'); c = self.expr(); self.eat('RPAREN')
                    return FuncCallNode('str_from_char', [c])
                elif prop == 'concat' and n == 'str':
            self.eat('LPAREN'); a = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')
            return FuncCallNode('str_concat', [a, b])
        elif prop in ('dot', 'similarity', 'add', 'scale', 'magnitude'):
            if prop == 'magnitude':
                if self.cur() and self.cur().type == 'LPAREN': self.eat('LPAREN'); self.eat('RPAREN')
                return VectorOpNode(n, prop)
            else:
                self.eat('LPAREN'); arg = self.expr(); self.eat('RPAREN')
                return VectorOpNode(n, prop, arg)
        elif prop == 'store':
            self.eat('LPAREN'); idx = self.expr(); self.eat('COMMA')
            v1 = self.expr(); self.eat('COMMA'); v2 = self.expr(); self.eat('COMMA'); v3 = self.expr()
            self.eat('RPAREN')
            return RAMStoreNode(n, idx, v1, v2, v3)
        elif prop == 'load':
            self.eat('LPAREN'); idx = self.expr(); self.eat('COMMA'); dim = self.expr(); self.eat('RPAREN')
            return RAMLoadNode(n, idx, dim)
        elif prop == 'read':
            self.eat('LPAREN'); filename = self.expr(); self.eat('RPAREN')
            return FileReadNode(filename)
        elif prop == 'write':
            self.eat('LPAREN'); filename = self.expr(); self.eat('COMMA'); content = self.expr(); self.eat('RPAREN')
            return FileWriteNode(filename, content)
        # DTSFS Raw Socket Methods
        elif prop == 'listen' and n == 'net':
            self.eat('LPAREN'); port = self.expr(); self.eat('RPAREN')
            return NetListenNode(port)
        elif prop == 'accept' and n == 'net':
            self.eat('LPAREN'); server = self.expr(); self.eat('RPAREN')
            return NetAcceptNode(server)
        elif prop == 'connect' and n == 'net':
            self.eat('LPAREN'); host = self.expr(); self.eat('COMMA'); port = self.expr(); self.eat('RPAREN')
            return NetConnectNode(host, port)
        elif prop == 'send' and n == 'net':
            self.eat('LPAREN'); sock = self.expr(); self.eat('COMMA'); data = self.expr(); self.eat('RPAREN')
            return NetSendNode(sock, data)
        elif prop == 'recv' and n == 'net':
            self.eat('LPAREN'); sock = self.expr(); self.eat('RPAREN')
            return NetRecvNode(sock)
        elif prop == 'close' and n == 'net':
            self.eat('LPAREN'); sock = self.expr(); self.eat('RPAREN')
            return NetCloseNode(sock)
        elif prop == 'get' and n == 'net':
            self.eat('LPAREN'); url = self.expr(); self.eat('RPAREN')
            return NetGetNode(url)
        elif prop == 'init' and n == 'gfx':
            self.eat('LPAREN'); self.eat('RPAREN')
            return GfxInitNode()
        elif prop == 'clear' and n == 'gfx':
            self.eat('LPAREN'); r = self.expr(); self.eat('COMMA'); g = self.expr(); self.eat('COMMA'); b = self.expr(); self.eat('RPAREN')
            return GfxClearNode(r, g, b)
        elif prop == 'present' and n == 'gfx':
            self.eat('LPAREN'); self.eat('RPAREN')
            return GfxPresentNode()
        elif prop == 'quit' and n == 'gfx':
            self.eat('LPAREN'); self.eat('RPAREN')
            return GfxQuitNode()
        else:
            return StructAccessNode(n, prop)
    def decl(self):
        kw = self.cur().value; self.eat('KEYWORD')
        n = self.cur().value; self.eat('IDENT')
        self.eat('ASSIGN')
        return DeclNode(kw, n, self.expr())
    def print_stmt(self):
        self.eat('KEYWORD'); self.eat('LPAREN')
        e = self.expr(); self.eat('RPAREN')
        return PrintNode(e)
    def for_stmt(self):
        self.eat('KEYWORD'); var = self.cur().value; self.eat('IDENT')
        self.eat('KEYWORD'); iter = self.or_expr(); self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        body = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            body.append(self.stmt())
        self.eat('DEDENT')
        return ForNode(var, iter, body)
    def while_stmt(self):
        self.eat('KEYWORD'); cond = self.or_expr(); self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        body = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            body.append(self.stmt())
        self.eat('DEDENT')
        return WhileNode(cond, body)
    def if_stmt(self):
        self.eat('KEYWORD')
        cond = self.or_expr()
        self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        body = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            body.append(self.stmt())
        self.eat('DEDENT')
        else_body = None
        if self.cur() and self.cur().type == 'KEYWORD' and self.cur().value == 'else':
            self.eat('KEYWORD'); self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
            else_body = []
            while self.cur() and self.cur().type != 'DEDENT':
                if self.cur().type == 'NEWLINE': self.pos += 1; continue
                else_body.append(self.stmt())
            self.eat('DEDENT')
        return IfNode(cond, body, else_body)
    def try_stmt(self):
        self.eat('KEYWORD'); self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        body = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            body.append(self.stmt())
        self.eat('DEDENT')
        self.eat('KEYWORD')
        catch_var = self.cur().value; self.eat('IDENT')
        self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        catch_body = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            catch_body.append(self.stmt())
        self.eat('DEDENT')
        return TryNode(body, catch_var, catch_body)
    def asm(self):
        self.eat('ASM'); c = self.cur().value; self.eat('STRING')
        return AsmNode(c)
    def func_def(self):
        self.eat('KEYWORD')
        name = self.cur().value; self.eat('IDENT')
        func_names.add(name)
        self.eat('LPAREN')
        params = []
        if self.cur() and self.cur().type != 'RPAREN':
            pname = self.cur().value; self.eat('IDENT')
            self.eat('COLON'); ptype = self.cur().value; self.eat('TYPE')
            params.append((pname, ptype))
            while self.cur() and self.cur().type == 'COMMA':
                self.eat('COMMA')
                pname = self.cur().value; self.eat('IDENT')
                self.eat('COLON'); ptype = self.cur().value; self.eat('TYPE')
                params.append((pname, ptype))
        self.eat('RPAREN')
        ret_type = 'void'
        if self.cur() and self.cur().type == 'ARROW':
            self.eat('ARROW'); ret_type = self.cur().value; self.eat('TYPE')
        self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        body = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            body.append(self.stmt())
        self.eat('DEDENT')
        return FuncDefNode(name, params, ret_type, body)
    def struct_def(self):
        self.eat('KEYWORD')
        name = self.cur().value; self.eat('IDENT')
        struct_names.add(name)
        self.eat('COLON'); self.eat('NEWLINE'); self.eat('INDENT')
        fields = []
        while self.cur() and self.cur().type != 'DEDENT':
            if self.cur().type == 'NEWLINE': self.pos += 1; continue
            fname = self.cur().value; self.eat('IDENT')
            self.eat('COLON'); ftype = self.cur().value; self.eat('TYPE')
            fields.append((fname, ftype))
        self.eat('DEDENT')
        return StructDefNode(name, fields)
    def import_stmt(self):
        self.eat('KEYWORD')
        module = self.cur().value; self.eat('IDENT')
        imported_modules.add(module)
        return ImportNode(module)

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

    def comparison(self):
        node = self.expr()
        while self.cur() and self.cur().type in ('GT', 'LT', 'EQ', 'NEQ', 'GTE', 'LTE'):
            op = self.cur().value; self.eat(self.cur().type)
            node = BinOpNode(node, op, self.expr())
        return node
    def expr(self):
        node = self.term()
        if self.cur() and self.cur().type == 'DOTDOT':
            self.eat('DOTDOT'); return RangeNode(node, self.term())
        while self.cur() and self.cur().type in ('PLUS', 'MINUS'):
            op = self.cur().value; self.eat(self.cur().type)
            node = BinOpNode(node, op, self.term())
        return node
    def term(self):
        node = self.factor()
        while self.cur() and self.cur().type in ('STAR', 'SLASH'):
            op = self.cur().value; self.eat(self.cur().type)
            node = BinOpNode(node, op, self.factor())
        return node
    def factor(self):
        t = self.cur()
        if t.type == 'KEYWORD' and t.value == 'not':
            self.eat('KEYWORD')
            return NotNode(self.factor())
        if t.type == 'AMP': self.eat('AMP'); n = self.cur().value; self.eat('IDENT'); return AddrNode(n)
        if t.type == 'STAR': self.eat('STAR'); n = self.cur().value; self.eat('IDENT'); return DerefNode(n)
        if t.type == 'NUMBER': self.eat('NUMBER'); return NumNode(float(t.value) if '.' in t.value else int(t.value))
        if t.type == 'STRING': self.eat('STRING'); return StrNode(t.value)
        if t.type == 'KEYWORD' and t.value == 'list':
            self.eat('KEYWORD'); self.eat('LPAREN'); self.eat('RPAREN')
            return ListCreateNode()
        if t.type == 'KEYWORD' and t.value == 'vector':
            self.eat('KEYWORD'); self.eat('LPAREN')
            elements = []
            if self.cur() and self.cur().type != 'RPAREN':
                elements.append(self.expr())
                while self.cur() and self.cur().type == 'COMMA':
                    self.eat('COMMA'); elements.append(self.expr())
            self.eat('RPAREN')
            return VectorCreateNode(elements)
        if t.type == 'KEYWORD' and t.value == 'ram':
            self.eat('KEYWORD'); self.eat('LPAREN')
            slots = self.expr()
            self.eat('RPAREN')
            return RAMCreateNode(slots)
        if t.type == 'IDENT':
            n = t.value; self.eat('IDENT')
            if self.cur() and self.cur().type == 'LPAREN':
                if n in struct_names:
                    self.eat('LPAREN'); self.eat('RPAREN')
                    return StructCreateNode(n)
                self.eat('LPAREN')
                args = []
                if self.cur() and self.cur().type != 'RPAREN':
                    args.append(self.expr())
                    while self.cur() and self.cur().type == 'COMMA':
                        self.eat('COMMA'); args.append(self.expr())
                self.eat('RPAREN')
                return FuncCallNode(n, args)
            if self.cur() and self.cur().type == 'DOT':
                self.eat('DOT')
                prop = self.cur().value; self.eat('IDENT')
                node = self._handle_dot_method(n, prop)
                if self.cur() and self.cur().type == 'LPAREN':
                    self.eat('LPAREN')
                    args = []
                    if self.cur() and self.cur().type != 'RPAREN':
                        args.append(self.expr())
                        while self.cur() and self.cur().type == 'COMMA':
                            self.eat('COMMA'); args.append(self.expr())
                    self.eat('RPAREN')
                    return FuncCallNode(node, args)
                return node
            if self.cur() and self.cur().type == 'LBRACKET':
                self.eat('LBRACKET'); idx = self.expr(); self.eat('RBRACKET')
                return ArrayAccessNode(n, idx)
            return VarNode(n)
        if t.type == 'LPAREN': self.eat('LPAREN'); n = self.comparison(); self.eat('RPAREN'); return n
        if t.type == 'LBRACKET':
            self.eat('LBRACKET'); elements = []
            if self.cur() and self.cur().type != 'RBRACKET':
                elements.append(self.expr())
                while self.cur() and self.cur().type == 'COMMA':
                    self.eat('COMMA'); elements.append(self.expr())
            self.eat('RBRACKET')
            return ArrayLiteralNode(elements)
        raise RuntimeError(f'[PARSE ERROR] Unexpected token: {t}')

list_vars = set()
string_vars = set()
string_vars = set()
string_vars = set()

def transpile(n, indent=1):
    ind = "    " * indent
    if isinstance(n, NumNode): return str(n.v)
    if isinstance(n, StrNode): return n.v
    if isinstance(n, VarNode): return n.n
    if isinstance(n, AddrNode): return f"&{n.n}"
    if isinstance(n, DerefNode): return f"*{n.n}"
    if isinstance(n, AsmNode): return f'{ind}__asm__ volatile ("{n.c.strip(chr(34))}");'
    if isinstance(n, ListCreateNode): return ""
    if isinstance(n, ListPushNode): return f"{ind}list_push(&{n.name}, {transpile(n.val, 0)});"
    if isinstance(n, ListLenNode): return f"{n.name}.size"
    if isinstance(n, VectorCreateNode): return f"{{{', '.join([transpile(e, 0) for e in n.elements])}}}"
    if isinstance(n, VectorOpNode):
        if n.op == 'dot': return f"vec_dot({n.name}, {transpile(n.arg, 0)})"
        elif n.op == 'similarity': return f"vec_similarity({n.name}, {transpile(n.arg, 0)})"
        elif n.op == 'magnitude': return f"vec_magnitude({n.name})"
    if isinstance(n, RAMCreateNode):
        return f"calloc({transpile(n.slots, 0)} * 3, sizeof(double))"
    if isinstance(n, RAMStoreNode):
        return f"{ind}{n.name}[({transpile(n.idx, 0)} * 3) + 0] = {transpile(n.v1, 0)};\n{ind}{n.name}[({transpile(n.idx, 0)} * 3) + 1] = {transpile(n.v2, 0)};\n{ind}{n.name}[({transpile(n.idx, 0)} * 3) + 2] = {transpile(n.v3, 0)};"
    if isinstance(n, RAMLoadNode):
        return f"{n.name}[({transpile(n.idx, 0)} * 3) + {transpile(n.dim, 0)}]"
    if isinstance(n, FuncDefNode):
        params = ", ".join([f"{map_type(t)} {p}" for p, t in n.params])
        ret = map_type(n.ret_type)
        body = "\n".join([transpile_stmt(s, 1) for s in n.body])
        return f"{ret} {n.name}({params}) {{\n{body}\n}}"
    if isinstance(n, FuncCallNode):
        if isinstance(n.name, StructAccessNode):
            func_name = n.name.field
        else:
            func_name = n.name
        args = ", ".join([transpile(a, 0) for a in n.args])
        return f"{func_name}({args})"
    if isinstance(n, ReturnNode):
        return f"{ind}return {transpile(n.expr, 0)};"
    if isinstance(n, StructDefNode):
        fields = "\n".join([f"    {map_type(t)} {f};" for f, t in n.fields])
        return f"typedef struct {{\n{fields}\n}} {n.name};"
    if isinstance(n, StructCreateNode):
        return f"(struct {n.name}){{0}}"
    if isinstance(n, StructAccessNode):
        return f"{n.obj}.{n.field}"
    if isinstance(n, StructAssignNode):
        return f"{ind}{n.obj}.{n.field} = {transpile(n.val, 0)};"
    if isinstance(n, ArrayLiteralNode): return f"{{{', '.join([transpile(e, 0) for e in n.elements])}}}"
    if isinstance(n, ArrayAccessNode):
        if n.name in list_vars: return f"{n.name}.data[{transpile(n.idx, 0)}]"
        return f"{n.name}[{transpile(n.idx, 0)}]"
    if isinstance(n, DeclNode):
        if isinstance(n.e, ListCreateNode):
            list_vars.add(n.n)
            return f"{ind}ListInt {n.n} = {{0, 0, 0}};"
        if isinstance(n.e, VectorCreateNode):
            size = len(n.e.elements)
            return f"{ind}double {n.n}[{size}] = {{{', '.join([transpile(e, 0) for e in n.e.elements])}}}; int {n.n}_size = {size};"
        if isinstance(n.e, RAMCreateNode):
            return f"{ind}double* {n.n} = (double*)calloc({transpile(n.e.slots, 0)} * 3, sizeof(double));"
        if isinstance(n.e, StructCreateNode):
            return f"{ind}{n.e.name} {n.n} = {{0}};"
        if isinstance(n.e, ArrayLiteralNode):
            ct = 'double' if any(isinstance(e, NumNode) and isinstance(e.v, float) for e in n.e.elements) else 'int'
            return f"{ind}{ct} {n.n}[] = {{{', '.join([transpile(e, 0) for e in n.e.elements])}}};"
        if isinstance(n.e, (FileReadNode, NetGetNode, NetRecvNode)):
            string_vars.add(n.n)
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get', 'str_concat', 'str_from_char'):
                string_vars.add(n.n)
                return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, StrNode):
            string_vars.add(n.n)
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, NetGetNode):
            return f"{ind}char* {n.n} = net_get({transpile(n.e.url, 0)});"
        if isinstance(n.e, NetRecvNode):
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, NetRecvNode):
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, (NetListenNode, NetConnectNode, NetAcceptNode)):
            return f"{ind}int {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, NetSendNode):
            return f"{ind}int {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, (FileReadNode, NetGetNode, NetRecvNode)):
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ('dtsfs_encode', 'dtsfs_decode', 'net_recv', 'file_read', 'net_get', 'str_concat', 'str_from_char'):
                return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        if isinstance(n.e, StrNode):
            return f"{ind}char* {n.n} = {transpile(n.e, 0)};"
        ct = "int*" if isinstance(n.e, AddrNode) else ("double" if isinstance(n.e, NumNode) and isinstance(n.e.v, float) else "int")
        return f"{ind}{ct} {n.n} = {transpile(n.e, 0)};"
    if isinstance(n, AssignNode): return f"{ind}{n.n} = {transpile(n.e, 0)};"
    if isinstance(n, DerefAssignNode): return f"{ind}*{n.n} = {transpile(n.e, 0)};"
    if isinstance(n, ArrayAssignNode):
        if n.name in list_vars: return f"{ind}{n.name}.data[{transpile(n.idx, 0)}] = {transpile(n.val, 0)};"
        return f"{ind}{n.name}[{transpile(n.idx, 0)}] = {transpile(n.val, 0)};"
    if isinstance(n, LogicalOpNode):
        return f"({transpile(n.l, 0)} {n.op} {transpile(n.r, 0)})"
    if isinstance(n, NotNode):
        return f"(!{transpile(n.expr, 0)})"
    if isinstance(n, BinOpNode): return f"({transpile(n.l, 0)} {n.op} {transpile(n.r, 0)})"
    if isinstance(n, PrintNode):
        inner = transpile(n.e, 0)
        if isinstance(n.e, VarNode) and var_type.get(n.e.n) == 'double': return f'{ind}printf("%f\\n", {inner});'
        if isinstance(n.e, FuncCallNode):
            _fn = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if func_ret.get(_fn) == 'Float' or _fn in ('vec_dot','vec_magnitude','vec_similarity'): return f'{ind}printf("%f\\n", {inner});'
        if isinstance(n.e, StrNode): return f'{ind}printf("{inner[1:-1]}\\n");'
        if isinstance(n.e, (VectorOpNode, RAMLoadNode)): return f'{ind}printf("%f\\n", {inner});'
        if isinstance(n.e, (FileReadNode, NetGetNode, NetRecvNode)): return f'{ind}printf("%s\\n", {inner});'
        if isinstance(n.e, FuncCallNode):
            fname = n.e.name.field if isinstance(n.e.name, StructAccessNode) else n.e.name
            if fname in ("dtsfs_encode", "dtsfs_decode", "net_recv", "file_read", "net_get"):
                return f'{ind}printf("%s\\n", {inner});'
            return f'{ind}printf("%d\\n", {inner});'
        if isinstance(n.e, VarNode) and n.e.n in string_vars: return f'{ind}printf("%s\\n", {inner});'
        return f'{ind}printf("%d\\n", {inner});'
    if isinstance(n, ForNode):
        if isinstance(n.iter, RangeNode):
            body = "\n".join([transpile_stmt(s, indent + 1) for s in n.body])
            return f"{ind}for (int {n.var} = {transpile(n.iter.start, 0)}; {n.var} < {transpile(n.iter.end, 0)}; {n.var}++) {{\n{body}\n{ind}}}"
        return f"{ind}// For loop over collection"
    if isinstance(n, WhileNode):
        body = "\n".join([transpile_stmt(s, indent + 1) for s in n.body])
        return f"{ind}while ({transpile(n.cond, 0)}) {{\n{body}\n{ind}}}"
    if isinstance(n, IfNode):
        cond = transpile(n.cond, 0)
        body = "\n".join([transpile_stmt(s, indent + 1) for s in n.body])
        if n.else_body:
            else_block = "\n".join([transpile_stmt(s, indent + 1) for s in n.else_body])
            return f"{ind}if ({cond}) {{\n{body}\n{ind}}} else {{\n{else_block}\n{ind}}}"
        return f"{ind}if ({cond}) {{\n{body}\n{ind}}}"
    if isinstance(n, TryNode):
        body = "\n".join([transpile_stmt(s, indent + 1) for s in n.body])
        catch_body = "\n".join([transpile_stmt(s, indent + 1) for s in n.catch_body])
        catch_body = catch_body.replace(f'printf("%d\\n", {n.catch_var});', f'printf("%s\\n", {n.catch_var});')
        return f"""{ind}{{
{ind}    if (setjmp(_hcode_env) == 0) {{
{body}
{ind}    }} else {{
{ind}        const char* {n.catch_var} = hcode_exception_msg;
{catch_body}
{ind}    }}
{ind}}}"""
    if isinstance(n, ThrowNode):
        return f"{ind}hcode_throw({transpile(n.expr, 0)});"
    if isinstance(n, FileReadNode): return f"file_read({transpile(n.filename, 0)})"
    if isinstance(n, FileWriteNode): return f"{ind}file_write({transpile(n.filename, 0)}, {transpile(n.content, 0)});"
    if isinstance(n, NetGetNode): return f"net_get({transpile(n.url, 0)})"
    if isinstance(n, NetListenNode): return f"net_listen({transpile(n.port, 0)})"
    if isinstance(n, NetAcceptNode): return f"net_accept({transpile(n.server, 0)})"
    if isinstance(n, NetConnectNode): return f"net_connect({transpile(n.host, 0)}, {transpile(n.port, 0)})"
    if isinstance(n, NetSendNode): return f"net_send({transpile(n.sock, 0)}, {transpile(n.data, 0)});";
    if isinstance(n, NetRecvNode): return f"net_recv({transpile(n.sock, 0)})"
    if isinstance(n, NetCloseNode): return f"{ind}net_close({transpile(n.sock, 0)});"
    if isinstance(n, GfxInitNode): return f"{ind}gfx_init();"
    if isinstance(n, GfxClearNode): return f"{ind}gfx_clear({transpile(n.r, 0)}, {transpile(n.g, 0)}, {transpile(n.b, 0)});"
    if isinstance(n, GfxPresentNode): return f"{ind}gfx_present();"
    if isinstance(n, GfxQuitNode): return f"{ind}gfx_quit();"
    if isinstance(n, BreakNode): return f"{ind}break;"
    if isinstance(n, ContinueNode): return f"{ind}continue;"
    if isinstance(n, RangeNode): return f"range({transpile(n.start, 0)}, {transpile(n.end, 0)})"
    if isinstance(n, ImportNode): return f"// Import: {n.module}"
    return ""


def transpile_stmt(n, indent=1):
    out = transpile(n, indent)
    if isinstance(n, (FuncCallNode, NetSendNode)):
        if not out.rstrip().endswith(';'):
            out = out + ';'
    return out

def load_stdlib(module_name):
    stdlib_paths = [
        f"stdlib/{module_name}.hcode",
        f"~/hcode/stdlib/{module_name}.hcode",
        f"{os.path.dirname(os.path.abspath(__file__))}/stdlib/{module_name}.hcode",
    ]
    for path in stdlib_paths:
        if os.path.exists(path):
            with open(path, 'r') as f:
                return f.read()
    return None

def preprocess_imports(source, base_dir="."):
    lines = source.split('\n')
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('import '):
            module = stripped[7:].strip()
            module_code = load_stdlib(module)
            if module_code is None:
                local_path = os.path.join(base_dir, f"{module}.hcode")
                if os.path.exists(local_path):
                    with open(local_path, 'r') as f:
                        module_code = f.read()
            if module_code:
                module_code = preprocess_imports(module_code, base_dir)
                result.append(module_code)
            else:
                result.append(f"// WARNING: Module '{module}' not found")
        else:
            result.append(line)
    return '\n'.join(result)

if len(sys.argv) < 2:
    print("Usage: python hcode_compiler.py <file.hcode>"); sys.exit(1)

filename = sys.argv[1]
with open(filename, 'r') as f: hcode_source = f.read()

base_dir = os.path.dirname(os.path.abspath(filename))
hcode_source = preprocess_imports(hcode_source, base_dir)

list_vars.clear(); struct_names.clear(); func_names.clear(); imported_modules.clear(); string_vars.clear(); string_vars.clear()
ast = Parser(lex(hcode_source)).parse()

def _collect_strings(nodes):
    for nd in nodes:
        if isinstance(nd, DeclNode):
            x = nd.e
            if isinstance(x, (StrNode, FileReadNode, NetGetNode, NetRecvNode)):
                string_vars.add(nd.n)
            elif isinstance(x, FuncCallNode):
                fn = x.name.field if isinstance(x.name, StructAccessNode) else x.name
                if fn in ('dtsfs_encode','dtsfs_decode','dtsfs_encrypt','dtsfs_decrypt','net_recv','file_read','net_get'):
                    string_vars.add(nd.n)
        for at in ('body','else_body','catch_body'):
            b = getattr(nd, at, None)
            if isinstance(b, list):
                _collect_strings(b)

string_vars.clear()
_collect_strings(ast)

func_ret = {}
var_type = {}

def _collect_funcs(nodes):
    for nd in nodes:
        if isinstance(nd, FuncDefNode):
            func_ret[nd.name] = nd.ret_type
        for a in ('body','else_body','catch_body'):
            b = getattr(nd, a, None)
            if isinstance(b, list): _collect_funcs(b)

def _collect_types(nodes):
    for nd in nodes:
        if isinstance(nd, DeclNode):
            x = nd.e; t = None
            if isinstance(x, StrNode): t = 'char*'
            elif isinstance(x, NumNode): t = 'double' if isinstance(x.v, float) else 'int'
            elif isinstance(x, ArrayLiteralNode):
                t = 'double*' if any(isinstance(e, NumNode) and isinstance(e.v, float) for e in x.elements) else 'int*'
            elif isinstance(x, (FileReadNode, NetGetNode, NetRecvNode)): t = 'char*'
            elif isinstance(x, (VectorOpNode, RAMLoadNode)): t = 'double'
            elif isinstance(x, FuncCallNode):
                fn = x.name.field if isinstance(x.name, StructAccessNode) else x.name
                rt = func_ret.get(fn)
                if rt: t = map_type(rt)
                elif fn in ('str_concat', 'str_from_char'): t = 'char*'
                elif fn in ('str_len', 'str_char_at'): t = 'int'
                elif fn in ('net_recv','file_read','net_get'): t = 'char*'
                elif fn in ('vec_dot','vec_magnitude','vec_similarity'): t = 'double'
            if t: var_type[nd.n] = t
        for a in ('body','else_body','catch_body'):
            b = getattr(nd, a, None)
            if isinstance(b, list): _collect_types(b)

_collect_funcs(ast)
_collect_types(ast)



c_code = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <setjmp.h>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>

typedef struct { int* data; int size; int capacity; } ListInt;
void list_push(ListInt* list, int value) {
    if (list->size >= list->capacity) {
        list->capacity = list->capacity == 0 ? 4 : list->capacity * 2;
        list->data = (int*)realloc(list->data, list->capacity * sizeof(int));
    }
    list->data[list->size++] = value;
}
double vec_dot(double* a, double* b) { double s=0; for(int i=0;i<3;i++) s+=a[i]*b[i]; return s; }
double vec_magnitude(double* v) { double s=0; for(int i=0;i<3;i++) s+=v[i]*v[i]; return sqrt(s); }
double vec_similarity(double* a, double* b) { return vec_dot(a, b) / (vec_magnitude(a) * vec_magnitude(b)); }

char* file_read(const char* filename) {
    FILE* f = fopen(filename, "r");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    rewind(f);
    char* buffer = (char*)malloc(size + 1);
    fread(buffer, 1, size, f);
    buffer[size] = '\\0';
    fclose(f);
    return buffer;
}

void file_write(const char* filename, const char* content) {
    FILE* f = fopen(filename, "w");
    if (f) { fputs(content, f); fclose(f); }
}

typedef jmp_buf hcode_jmp_buf;
static hcode_jmp_buf _hcode_env;
static const char* hcode_exception_msg = "";
void hcode_throw(const char* msg) {
    hcode_exception_msg = msg;
    longjmp(_hcode_env, 1);
}

char* net_get(const char* url) {
    char cmd[512];
    snprintf(cmd, sizeof(cmd), "curl -s '%s'", url);
    FILE* fp = popen(cmd, "r");
    if (!fp) return "Error: Could not execute curl";
    char* buffer = (char*)malloc(4096);
    if (fread(buffer, 1, 4095, fp) > 0) buffer[4095] = '\\0';
    else buffer[0] = '\\0';
    pclose(fp);
    return buffer;
}

// ==========================================
// DTSFS RAW SOCKET ENGINE
// ==========================================

// H-CODE STRING PRIMITIVES

char* str_from_char(int c) {
    char* buf = (char*)malloc(2);
    buf[0] = (char)c;
    buf[1] = '\0';
    return buf;
}

int str_len(const char* s) { return s ? strlen(s) : 0; }
int str_char_at(const char* s, int i) { return s ? (int)s[i] : 0; }
char* str_concat(const char* a, const char* b) {
    if (!a) a = ""; if (!b) b = "";
    size_t la = strlen(a), lb = strlen(b);
    char* res = (char*)malloc(la + lb + 1);
    strcpy(res, a); strcpy(res + la, b);
    return res;
}

int net_listen(int port) {
    int server = socket(AF_INET, SOCK_STREAM, 0);
    if (server < 0) return -1;
    int opt = 1;
    setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
    struct sockaddr_in addr;
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = INADDR_ANY;
    addr.sin_port = htons(port);
    if (bind(server, (struct sockaddr*)&addr, sizeof(addr)) < 0) { close(server); return -1; }
    if (listen(server, 5) < 0) { close(server); return -1; }
    return server;
}

int net_accept(int server) {
    struct sockaddr_in client_addr;
    socklen_t len = sizeof(client_addr);
    return accept(server, (struct sockaddr*)&client_addr, &len);
}

int net_connect(const char* host, int port) {
    int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock < 0) return -1;
    struct sockaddr_in addr;
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    inet_pton(AF_INET, host, &addr.sin_addr);
    if (connect(sock, (struct sockaddr*)&addr, sizeof(addr)) < 0) { close(sock); return -1; }
    return sock;
}

int net_send(int sock, const char* data) {;
    return send(sock, data, strlen(data), 0);
}

char* net_recv(int sock) {
    char* buffer = (char*)malloc(4096);
    int n = recv(sock, buffer, 4095, 0);
    if (n <= 0) { buffer[0] = '\\0'; return buffer; }
    buffer[n] = '\\0';
    return buffer;
}

void net_close(int sock) {
    close(sock);
}

"""


c_code += """
#include <pthread.h>
#include <time.h>

typedef struct { int* a; int* b; int lo; int hi; long long part; } ParArg;

static void* par_dot_worker(void* v) {
    ParArg* g = (ParArg*)v;
    long long s = 0;
    for (int i = g->lo; i < g->hi; i++) s += (long long)g->a[i] * g->b[i];
    g->part = s;
    return NULL;
}

long long par_dot(int* a, int* b, int n) {
    int T = 8;
    pthread_t th[8];
    ParArg g[8];
    int chunk = n / T;
    if (chunk < 1) chunk = 1;
    for (int t = 0; t < T; t++) {
        g[t].a = a; g[t].b = b;
        g[t].lo = t * chunk;
        g[t].hi = (t == T - 1) ? n : (t + 1) * chunk;
        if (g[t].lo > n) g[t].lo = n;
        g[t].part = 0;
        pthread_create(&th[t], NULL, par_dot_worker, &g[t]);
    }
    long long total = 0;
    for (int t = 0; t < T; t++) { pthread_join(th[t], NULL); total += g[t].part; }
    return total;
}

static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1000.0 + ts.tv_nsec / 1000000.0;
}

int bench_dot(int n) {
    int* a = (int*)malloc((size_t)n * sizeof(int));
    int* b = (int*)malloc((size_t)n * sizeof(int));
    if (!a || !b) { printf("alloc failed\\n"); return 1; }
    for (int i = 0; i < n; i++) { a[i] = i % 100; b[i] = (i % 50) + 1; }

    double t0 = now_ms();
    long long seq = 0;
    for (int i = 0; i < n; i++) seq += (long long)a[i] * b[i];
    double t1 = now_ms();

    long long par = par_dot(a, b, n);
    double t2 = now_ms();

    printf("elements      : %d\\n", n);
    printf("sequential    : %.2f ms\\n", t1 - t0);
    printf("parallel x8   : %.2f ms\\n", t2 - t1);
    printf("speedup       : %.2fx\\n", (t1 - t0) / (t2 - t1));
    printf("results match : %s\\n", seq == par ? "YES" : "NO");

    free(a); free(b);
    return 0;
}
"""

top_level = []
main_code = []
for node in ast:
    if isinstance(node, (FuncDefNode, StructDefNode)):
        top_level.append(node)
    elif not isinstance(node, ImportNode):
        main_code.append(node)

for node in top_level:
    c_code += transpile(node) + "\n\n"

c_code += "int main() {\n"
for node in main_code:
    c_code += transpile_stmt(node) + "\n"
c_code += "    return 0;\n}\n"

with open("output.c", "w") as f: f.write(c_code)
os.system("clang output.c -O2 -o hcode_app -lm -pthread 2>&1 && ./hcode_app")
