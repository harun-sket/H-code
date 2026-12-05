import re

# 1. Define the "DNA" of H-code
TOKEN_SPEC = [
    ('KEYWORD',  r'\b(func|let|var|asm|borrow|own|struct|methods|if|else|return|self)\b'),
    ('TYPE',     r'\b(Int|Float|String|Bool)\b'),
    ('ARROW',    r'->'),
    ('POINTER',  r'[*&]'),
    ('ASSIGN',   r'='),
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
        yield kind, value, line_num, col

# ==========================================
# TEST DRIVE: Real H-Code!
# ==========================================
hcode_source = """
func calculate_damage(base_dmg, multiplier: Float) -> Int:
    let score_ptr = &base_dmg
    return base_dmg * multiplier
"""

print("🔥 INITIALIZING H-CODE LEXER... 🔥\n")
print("--- RAW TOKENS ---")

for token in lex(hcode_source):
    kind, value, line, col = token
    print(f"Line {line} | Col {col:2} | Type: {kind:8} | Value: '{value}'")
