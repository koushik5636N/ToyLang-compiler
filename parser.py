from lexer import *
from ast_nodes import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = -1
        self.current_token = None
        self.advance()

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        return self.current_token

    def match(self, type_, value=None):
        if self.current_token.type == type_ and (value is None or self.current_token.value == value):
            self.advance()
            return True
        return False

    def expect(self, type_, value=None):
        if self.match(type_, value):
            return True
        expected = value if value else type_
        raise SyntaxError(f"Expected {expected}, got {self.current_token.type} '{self.current_token.value}'")

    def parse(self):
        statements = []
        while self.current_token.type != EOF:
            statements.append(self.parse_statement())
        return ProgramNode(statements)

    def parse_statement(self):
        if self.current_token.type == EXTERN:
            return self.parse_extern()
        elif self.current_token.type == DEF:
            return self.parse_def()
        elif self.current_token.type == LET:
            return self.parse_let()
        elif self.current_token.type == RETURN:
            return self.parse_return()
        else:
            # Maybe a function call as a statement
            expr = self.parse_expression()
            self.expect(PUNCTUATION, ';')
            return expr

    def parse_extern(self):
        self.advance() # consume extern
        name = self.current_token.value
        self.expect(IDENTIFIER)
        self.expect(PUNCTUATION, '(')
        arg_types = []
        while self.current_token.type != PUNCTUATION or self.current_token.value != ')':
            self.expect(IDENTIFIER) # arg name
            self.expect(PUNCTUATION, ':')
            arg_type = self.current_token.value
            self.expect(TYPE)
            arg_types.append(arg_type)
            if self.match(PUNCTUATION, ','):
                continue
            else:
                break
        self.expect(PUNCTUATION, ')')
        self.expect(ARROW)
        return_type = self.current_token.value
        self.expect(TYPE)
        self.expect(PUNCTUATION, ';')
        return ExternDeclNode(name, arg_types, return_type)

    def parse_def(self):
        self.advance() # consume def
        name = self.current_token.value
        self.expect(IDENTIFIER)
        self.expect(PUNCTUATION, '(')
        args = []
        while self.current_token.type != PUNCTUATION or self.current_token.value != ')':
            arg_name = self.current_token.value
            self.expect(IDENTIFIER)
            self.expect(PUNCTUATION, ':')
            arg_type = self.current_token.value
            self.expect(TYPE)
            args.append((arg_name, arg_type))
            if self.match(PUNCTUATION, ','):
                continue
            else:
                break
        self.expect(PUNCTUATION, ')')
        
        return_type = 'void'
        if self.match(ARROW):
            return_type = self.current_token.value
            self.expect(TYPE)
            
        self.expect(PUNCTUATION, '{')
        body = []
        while self.current_token.type != PUNCTUATION or self.current_token.value != '}':
            body.append(self.parse_statement())
        self.expect(PUNCTUATION, '}')
        return FunctionDefNode(name, args, return_type, body)

    def parse_let(self):
        self.advance() # let
        name = self.current_token.value
        self.expect(IDENTIFIER)
        self.expect(PUNCTUATION, ':')
        var_type = self.current_token.value
        self.expect(TYPE)
        self.expect(OPERATOR, '=')
        value = self.parse_expression()
        self.expect(PUNCTUATION, ';')
        return VarDeclNode(name, var_type, value)

    def parse_return(self):
        self.advance() # return
        if self.match(PUNCTUATION, ';'):
            return ReturnNode(None)
        value = self.parse_expression()
        self.expect(PUNCTUATION, ';')
        return ReturnNode(value)

    def parse_expression(self):
        return self.parse_additive()

    def parse_additive(self):
        left = self.parse_multiplicative()
        while self.current_token.type == OPERATOR and self.current_token.value in ('+', '-'):
            op = self.current_token.value
            self.advance()
            right = self.parse_multiplicative()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_multiplicative(self):
        left = self.parse_primary()
        while self.current_token.type == OPERATOR and self.current_token.value in ('*', '/'):
            op = self.current_token.value
            self.advance()
            right = self.parse_primary()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_primary(self):
        token = self.current_token
        if token.type == NUMBER:
            self.advance()
            return NumberNode(float(token.value) if '.' in token.value else int(token.value), 'float' if '.' in token.value else 'int')
        elif token.type == STRING:
            self.advance()
            return StringNode(token.value)
        elif token.type == IDENTIFIER:
            self.advance()
            if self.match(PUNCTUATION, '('):
                # Function call
                args = []
                while self.current_token.type != PUNCTUATION or self.current_token.value != ')':
                    args.append(self.parse_expression())
                    if self.match(PUNCTUATION, ','):
                        continue
                    else:
                        break
                self.expect(PUNCTUATION, ')')
                return FunctionCallNode(token.value, args)
            else:
                return IdentifierNode(token.value)
        elif self.match(PUNCTUATION, '('):
            expr = self.parse_expression()
            self.expect(PUNCTUATION, ')')
            return expr
        else:
            raise SyntaxError(f"Unexpected token in expression: {token}")
