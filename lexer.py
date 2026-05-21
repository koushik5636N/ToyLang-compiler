import re

# Token types
EOF = 'EOF'
DEF = 'DEF'
EXTERN = 'EXTERN'
LET = 'LET'
RETURN = 'RETURN'
IDENTIFIER = 'IDENTIFIER'
NUMBER = 'NUMBER'
STRING = 'STRING'
OPERATOR = 'OPERATOR'
PUNCTUATION = 'PUNCTUATION'
TYPE = 'TYPE'
ARROW = 'ARROW'

# Define our regular expressions for tokens
token_exprs = [
    (r'[ \n\t]+', None),
    (r'#.*', None),
    (r'->', ARROW),
    (r'def\b', DEF),
    (r'extern\b', EXTERN),
    (r'let\b', LET),
    (r'return\b', RETURN),
    (r'int\b|float\b|i8\*', TYPE),
    (r'[a-zA-Z_][a-zA-Z0-9_]*', IDENTIFIER),
    (r'\d+\.\d+', NUMBER),
    (r'\d+', NUMBER),
    (r'"[^"]*"', STRING),
    (r'==|!=|<=|>=|[-+*/=><]', OPERATOR),
    (r'[():;{},]', PUNCTUATION),
]

class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value
    
    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)})"

class Lexer:
    def __init__(self, code):
        self.code = code
        self.pos = 0
        self.tokens = []
        self.tokenize()

    def tokenize(self):
        while self.pos < len(self.code):
            match = None
            for pattern, tag in token_exprs:
                regex = re.compile(pattern)
                match = regex.match(self.code, self.pos)
                if match:
                    text = match.group(0)
                    if tag:
                        if tag == NUMBER:
                            self.tokens.append(Token(tag, text))
                        elif tag == STRING:
                            # remove quotes
                            self.tokens.append(Token(tag, text[1:-1]))
                        else:
                            self.tokens.append(Token(tag, text))
                    self.pos = match.end(0)
                    break
            if not match:
                raise SyntaxError(f"Illegal character at pos {self.pos}: {self.code[self.pos]}")
        self.tokens.append(Token(EOF, ''))

    def get_tokens(self):
        return self.tokens
