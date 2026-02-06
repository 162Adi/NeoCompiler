"""
Parser for the mini C++ compiler.
Converts tokens into an Abstract Syntax Tree (AST).
"""

from typing import List, Optional
from .lexer import Token, TokenType, LexerError
from .ast import (
    ASTNode, ProgramNode, MainFunctionNode, BlockNode,
    ForLoopNode, WhileLoopNode, IfNode, VariableDeclNode, AssignmentNode,
    BinaryOpNode, VariableNode, IntegerNode, FloatNode, CharNode, BooleanNode, CoutNode, NodeType,
    ArrayDeclNode, ArrayAccessNode, ArrayAssignmentNode, StringNode
)





class ParseError(Exception):
    """Exception raised during parsing."""
    
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"ParseError at line {line}, column {column}: {message}")


class Parser:
    """Parser for C++-like syntax."""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def current_token(self) -> Token:
        """Get current token."""
        if self.pos >= len(self.tokens):
            return self.tokens[-1]  # EOF token
        return self.tokens[self.pos]
    
    def peek_token(self, offset: int = 1) -> Token:
        """Peek ahead at token."""
        pos = self.pos + offset
        if pos >= len(self.tokens):
            return self.tokens[-1]  # EOF token
        return self.tokens[pos]
    
    def advance(self) -> Token:
        """Move to next token."""
        if self.pos < len(self.tokens):
            token = self.tokens[self.pos]
            self.pos += 1
            return token
        return self.tokens[-1]  # EOF token
    
    def expect(self, token_type: TokenType, error_msg: Optional[str] = None) -> Token:
        """Expect a specific token type, raise error if not found."""
        token = self.current_token()
        if token.type != token_type:
            msg = error_msg or f"Expected {token_type.value}"
            msg += f". Found '{token.value}'"
            raise ParseError(msg, token.line, token.column)
        return self.advance()
    
    def parse(self) -> ProgramNode:
        """Parse tokens into AST."""
        program = self.parse_program()
        self.expect(TokenType.EOF, "Unexpected tokens after program")
        return program
    
    def parse_program(self) -> ProgramNode:
        """Parse a complete program."""
        main_func = self.parse_main_function()
        return ProgramNode(main_func, line=1)
    
    def parse_main_function(self) -> MainFunctionNode:
        """Parse int main() { ... }"""
        line = self.current_token().line
        
        # int main()
        self.expect(TokenType.INT, "Expected 'int' keyword")
        self.expect(TokenType.MAIN, "Expected 'main' keyword")
        self.expect(TokenType.LEFT_PAREN, "Expected '(' after 'main'")
        self.expect(TokenType.RIGHT_PAREN, "Expected ')' after 'main'")
        
        # { body }
        body = self.parse_block()
        
        return MainFunctionNode(body, line=line)
    
    def parse_block(self) -> BlockNode:
        """Parse { statements }"""
        line = self.current_token().line
        self.expect(TokenType.LEFT_BRACE, "Expected '{'")
        
        statements = []
        while self.current_token().type != TokenType.RIGHT_BRACE:
            if self.current_token().type == TokenType.EOF:
                raise ParseError("Expected '}' to close block", line, 0)
            
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        self.expect(TokenType.RIGHT_BRACE, "Expected '}'")
        return BlockNode(statements, line=line)
    
    def parse_statement(self) -> ASTNode:
        """Parse a statement."""
        token = self.current_token()
        
        if token.type in (TokenType.INT, TokenType.FLOAT, TokenType.CHAR, TokenType.BOOL):
            return self.parse_variable_declaration()
        elif token.type == TokenType.FOR:
            return self.parse_for_loop()
        elif token.type == TokenType.WHILE:
            return self.parse_while_loop()
        elif token.type == TokenType.IF:
            return self.parse_if_statement()
        elif token.type == TokenType.COUT:
            return self.parse_cout()
        elif token.type == TokenType.COUT:
            return self.parse_cout()
        elif token.type == TokenType.SEMICOLON:
            # Empty statement (common in C++: ;;)
            # User wants to be notified about extra semicolons
            raise ParseError("Extra semicolon found", token.line, token.column)
        elif token.type == TokenType.IDENTIFIER:
            # Could be assignment, array assignment, or expression
            next_token = self.peek_token()
            
            if next_token.type == TokenType.ASSIGN:
                return self.parse_assignment()
            elif next_token.type == TokenType.LEFT_BRACKET:
                # Check if it turns into an assignment: arr[i] = val;
                # Optimization: We can't easily peek far enough ahead. 
                # So verify if it's assignment or access expression.
                # A simple heuristic: check for '=' after ']'? No, index can be expression.
                
                # Let's try parsing the array access part first.
                # But wait, parse_statement consumes the token only if we call something that consumes it.
                # Here we haven't consumed anything.
                
                # Strategy: We'll peek. 
                # If we parse array access, we get an ArrayAccessNode.
                # If followed by '=', then it's assignment.
                # But current recursive descent structure makes this tricky without backtracking or re-parsing.
                # Actually, `parse_primary_expression` (called by `parse_expression`) handles `ArrayAccessNode`.
                # So if we call `parse_expression`, we get `ArrayAccessNode` (or expr containing it).
                # Then we check if next token is `=`.
                # BUT `parse_expression` handles operators. 
                # If we have `arr[0] = 5`, `parse_expression` will parse `arr[0]` then see `=`.
                # `=` is NOT a standard binary operator in our precedence list (unless we added it?).
                # In `lexer.py`, `ASSIGN` is a separate token.
                # `parse_expression` calls `parse_logical_or` ... `parse_primary`.
                # None of them consume `=`.
                # So `parse_expression` parses `arr[0]` and returns `ArrayAccessNode`.
                # The next token is `=`.
                
                expr = self.parse_expression()
                
                if self.current_token().type == TokenType.ASSIGN:
                    # It's an array assignment!
                    if isinstance(expr, ArrayAccessNode):
                        self.advance() # consume '='
                        value = self.parse_expression()
                        self.expect(TokenType.SEMICOLON, "Expected ';' after assignment")
                        return ArrayAssignmentNode(expr.name, expr.index, value, line=token.line)
                    else:
                        raise ParseError("Invalid assignment target", token.line, token.column)
                
                self.expect(TokenType.SEMICOLON, "Expected ';' after expression")
                return expr
                
            else:
                # Expression statement (like i++)
                expr = self.parse_expression()
                self.expect(TokenType.SEMICOLON, "Expected ';' after expression")
                return expr
        else:
            raise ParseError(f"Unexpected token: {token.value}", token.line, token.column)
    
    def parse_variable_declaration(self) -> VariableDeclNode:
        """Parse int x = value; or float y = 3.14; or char c = 'a'; or bool b = true;"""
        line = self.current_token().line
        type_token = self.current_token()
        
        # Determine the type
        if type_token.type == TokenType.INT:
            var_type = "int"
            self.advance()
        elif type_token.type == TokenType.FLOAT:
            var_type = "float"
            self.advance()
        elif type_token.type == TokenType.CHAR:
            var_type = "char"
            self.advance()
        elif type_token.type == TokenType.BOOL:
            var_type = "bool"
            self.advance()
        else:
            raise ParseError(f"Expected type keyword (int, float, char, bool)", type_token.line, type_token.column)
        
        name_token = self.expect(TokenType.IDENTIFIER, "Expected variable name")
        name = name_token.value
        
        # Check for array declaration: int arr[size]
        if self.current_token().type == TokenType.LEFT_BRACKET:
            self.advance() # consume '['
            
            size = None
            if self.current_token().type != TokenType.RIGHT_BRACKET:
                size = self.parse_expression()
            
            self.expect(TokenType.RIGHT_BRACKET, "Expected ']'")
            
            elements = None
            if self.current_token().type == TokenType.ASSIGN:
                self.advance() # consume '='
                
                # Check for array initialization list: { 1, 2, 3 }
                if self.current_token().type == TokenType.LEFT_BRACE:
                    self.advance() # consume '{'
                    elements = []
                    
                    if self.current_token().type != TokenType.RIGHT_BRACE:
                        elements.append(self.parse_expression())
                        while self.current_token().type == TokenType.COMMA:
                            self.advance() # consume ','
                            elements.append(self.parse_expression())
                    
                    self.expect(TokenType.RIGHT_BRACE, "Expected '}'")
                else:
                    # Single value assignment to array? Not standard C++, usually invalid
                    # But maybe they want strict C++?
                    # Let's assume standard C++ array init syntax only with {}
                    raise ParseError("Expected '{' for array initialization", self.current_token().line, self.current_token().column)
            
            self.expect(TokenType.SEMICOLON, "Expected ';' after array declaration")
            return ArrayDeclNode(var_type, name, size, elements, line=line)
            
        value = None
        if self.current_token().type == TokenType.ASSIGN:
            self.advance()  # consume '='
            value = self.parse_expression()
        
        # Check if the user forgot the assignment operator but provided a value
        # e.g., int i 0;
        elif self.current_token().type in (TokenType.INTEGER, TokenType.FLOAT_LITERAL, 
                                         TokenType.CHAR_LITERAL, TokenType.BOOLEAN_LITERAL, 
                                         TokenType.IDENTIFIER, TokenType.LEFT_PAREN):
             raise ParseError(f"Missing assignment operator '='? Found '{self.current_token().value}'", 
                            self.current_token().line, self.current_token().column)

        self.expect(TokenType.SEMICOLON, "Expected ';' after variable declaration")
        return VariableDeclNode(var_type, name, value, line=line)
    
    def parse_assignment(self) -> AssignmentNode:
        """Parse x = value;"""
        line = self.current_token().line
        name_token = self.expect(TokenType.IDENTIFIER, "Expected variable name")
        name = name_token.value
        
        self.expect(TokenType.ASSIGN, "Expected '='")
        value = self.parse_expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after assignment")
        
        return AssignmentNode(name, value, line=line)
    
    def parse_for_loop(self) -> ForLoopNode:
        """Parse for(init; condition; update) { body }"""
        line = self.current_token().line
        self.expect(TokenType.FOR, "Expected 'for' keyword")
        self.expect(TokenType.LEFT_PAREN, "Expected '(' after 'for'")
        
        # Parse init (optional)
        init = None
        if self.current_token().type != TokenType.SEMICOLON:
            if self.current_token().type in (TokenType.INT, TokenType.FLOAT, TokenType.CHAR, TokenType.BOOL):
                init = self.parse_variable_declaration()
            elif self.current_token().type == TokenType.IDENTIFIER and self.peek_token().type == TokenType.ASSIGN:
                init = self.parse_assignment()
            else:
                init = self.parse_expression()
                self.expect(TokenType.SEMICOLON, "Expected ';' after for loop initialization")
        else:
            self.advance()  # consume ';'
        
        # Parse condition (optional)
        condition = None
        if self.current_token().type != TokenType.SEMICOLON:
            condition = self.parse_expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after for loop condition")
        
        # Parse update (optional)
        update = None
        if self.current_token().type != TokenType.RIGHT_PAREN:
            update = self.parse_expression()
        self.expect(TokenType.RIGHT_PAREN, "Expected ')' after for loop update")
        
        # Parse body
        body = self.parse_block()
        
        return ForLoopNode(init, condition, update, body, line=line)
    
    def parse_while_loop(self) -> WhileLoopNode:
        """Parse while(condition) { body }"""
        line = self.current_token().line
        self.expect(TokenType.WHILE, "Expected 'while' keyword")
        self.expect(TokenType.LEFT_PAREN, "Expected '(' after 'while'")
        
        condition = self.parse_expression()
        self.expect(TokenType.RIGHT_PAREN, "Expected ')' after while condition")
        
        body = self.parse_block()
        
        return WhileLoopNode(condition, body, line=line)
    
    def parse_if_statement(self) -> IfNode:
        """Parse if(condition) { body } else { else_body }"""
        line = self.current_token().line
        self.expect(TokenType.IF, "Expected 'if' keyword")
        self.expect(TokenType.LEFT_PAREN, "Expected '(' after 'if'")
        
        condition = self.parse_expression()
        self.expect(TokenType.RIGHT_PAREN, "Expected ')' after if condition")
        
        body = self.parse_block()
        
        # Check for else clause
        else_body = None
        if self.current_token().type == TokenType.ELSE:
            self.advance()  # consume 'else'
            else_body = self.parse_block()
        
        return IfNode(condition, body, else_body, line=line)
    
    def parse_cout(self) -> CoutNode:
        """Parse cout << variable;"""
        line = self.current_token().line
        self.expect(TokenType.COUT, "Expected 'cout' keyword")
        self.expect(TokenType.LEFT_SHIFT, "Expected '<<' after 'cout'")
        
        expression = self.parse_expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after cout statement")
        
        return CoutNode(expression, line=line)
    
    def parse_expression(self) -> ASTNode:
        """Parse an expression (with operator precedence)."""
        return self.parse_logical_or_expression()
    
    def parse_logical_or_expression(self) -> ASTNode:
        """Parse logical OR: ||"""
        left = self.parse_logical_and_expression()
        
        while self.current_token().type == TokenType.LOGICAL_OR:
            op_token = self.advance()
            right = self.parse_logical_and_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_logical_and_expression(self) -> ASTNode:
        """Parse logical AND: &&"""
        left = self.parse_bitwise_or_expression()
        
        while self.current_token().type == TokenType.LOGICAL_AND:
            op_token = self.advance()
            right = self.parse_bitwise_or_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_bitwise_or_expression(self) -> ASTNode:
        """Parse bitwise OR: |"""
        left = self.parse_bitwise_xor_expression()
        
        while self.current_token().type == TokenType.BITWISE_OR:
            op_token = self.advance()
            right = self.parse_bitwise_xor_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_bitwise_xor_expression(self) -> ASTNode:
        """Parse bitwise XOR: ^"""
        left = self.parse_bitwise_and_expression()
        
        while self.current_token().type == TokenType.BITWISE_XOR:
            op_token = self.advance()
            right = self.parse_bitwise_and_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_bitwise_and_expression(self) -> ASTNode:
        """Parse bitwise AND: &"""
        left = self.parse_equality_expression()
        
        while self.current_token().type == TokenType.BITWISE_AND:
            op_token = self.advance()
            right = self.parse_equality_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_equality_expression(self) -> ASTNode:
        """Parse equality: =="""
        left = self.parse_relational_expression()
        
        while self.current_token().type == TokenType.EQUAL_EQUAL:
            op_token = self.advance()
            right = self.parse_relational_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_relational_expression(self) -> ASTNode:
        """Parse relational expressions: <, >, <=, >="""
        left = self.parse_shift_expression()
        
        while self.current_token().type in (
            TokenType.LESS, TokenType.GREATER, TokenType.LESS_EQUAL,
            TokenType.GREATER_EQUAL
        ):
            op_token = self.advance()
            right = self.parse_shift_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_shift_expression(self) -> ASTNode:
        """Parse bitwise shift: <<, >>"""
        left = self.parse_additive_expression()
        
        while self.current_token().type in (TokenType.LEFT_SHIFT, TokenType.RIGHT_SHIFT):
            op_token = self.advance()
            right = self.parse_additive_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_additive_expression(self) -> ASTNode:
        """Parse additive expressions: +, -"""
        left = self.parse_multiplicative_expression()
        
        while self.current_token().type in (TokenType.PLUS, TokenType.MINUS):
            op_token = self.advance()
            right = self.parse_multiplicative_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_multiplicative_expression(self) -> ASTNode:
        """Parse multiplicative expressions: *, /, %"""
        left = self.parse_unary_expression()
        
        while self.current_token().type in (TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            op_token = self.advance()
            right = self.parse_unary_expression()
            left = BinaryOpNode(op_token.value, left, right, line=op_token.line)
        
        return left
    
    def parse_unary_expression(self) -> ASTNode:
        """Parse unary expressions: !, ~, ++x, --x, or primary expressions."""
        token = self.current_token()
        
        if token.type == TokenType.LOGICAL_NOT:
            self.advance()
            expr = self.parse_unary_expression()  # Right-associative
            return BinaryOpNode("!", expr, IntegerNode(0, line=token.line), line=token.line)
        elif token.type == TokenType.BITWISE_NOT:
            self.advance()
            expr = self.parse_unary_expression()  # Right-associative
            return BinaryOpNode("~", expr, IntegerNode(0, line=token.line), line=token.line)
        elif token.type == TokenType.INCREMENT:
            self.advance()
            var = self.expect(TokenType.IDENTIFIER, "Expected variable after '++'")
            return BinaryOpNode("++", VariableNode(var.value, line=var.line), 
                              IntegerNode(1, line=var.line), line=token.line)
        elif token.type == TokenType.DECREMENT:
            self.advance()
            var = self.expect(TokenType.IDENTIFIER, "Expected variable after '--'")
            return BinaryOpNode("--", VariableNode(var.value, line=var.line),
                              IntegerNode(1, line=var.line), line=token.line)
        else:
            return self.parse_primary_expression()
    
    def parse_primary_expression(self) -> ASTNode:
        """Parse primary expressions: identifiers, integers, parentheses."""
        token = self.current_token()
        
        if token.type == TokenType.IDENTIFIER:
            # Check for postfix ++ or --
            if self.peek_token().type == TokenType.INCREMENT:
                self.advance()  # consume identifier
                self.advance()  # consume ++
                return BinaryOpNode("++", VariableNode(token.value, line=token.line),
                                  IntegerNode(1, line=token.line), line=token.line)
            elif self.peek_token().type == TokenType.DECREMENT:
                self.advance()  # consume identifier
                self.advance()  # consume --
                return BinaryOpNode("--", VariableNode(token.value, line=token.line),
                                  IntegerNode(1, line=token.line), line=token.line)
            elif self.peek_token().type == TokenType.LEFT_BRACKET:
                # Array access: arr[i]
                self.advance() # consume identifier
                self.advance() # consume '['
                
                index = self.parse_expression()
                
                self.expect(TokenType.RIGHT_BRACKET, "Expected ']' after array index")
                return ArrayAccessNode(token.value, index, line=token.line)
            else:
                self.advance()
                return VariableNode(token.value, line=token.line)
        elif token.type == TokenType.INTEGER:
            self.advance()
            return IntegerNode(int(token.value), line=token.line)
        elif token.type == TokenType.FLOAT_LITERAL:
            self.advance()
            return FloatNode(float(token.value), line=token.line)
        elif token.type == TokenType.CHAR_LITERAL:
            self.advance()
            return CharNode(token.value, line=token.line)
        elif token.type == TokenType.STRING_LITERAL:
            self.advance()
            return StringNode(token.value, line=token.line)
        elif token.type == TokenType.BOOLEAN_LITERAL:
            self.advance()
            bool_value = token.value.lower() == "true"
            return BooleanNode(bool_value, line=token.line)
        elif token.type == TokenType.LEFT_PAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RIGHT_PAREN, "Expected ')'")
            return expr
        else:
            raise ParseError(f"Unexpected token in expression: {token.value}", 
                           token.line, token.column)

