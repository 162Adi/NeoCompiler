"""
Lexer (Tokenizer) for the mini C++ compiler.
Converts source code into tokens.
"""

import re
from enum import Enum
from typing import List, Optional, Tuple


class TokenType(Enum):
    """Types of tokens."""
    # Keywords
    INT = "INT"
    FLOAT = "FLOAT"
    CHAR = "CHAR"
    BOOL = "BOOL"
    TRUE = "TRUE"
    FALSE = "FALSE"
    MAIN = "MAIN"
    FOR = "FOR"
    WHILE = "WHILE"
    IF = "IF"
    ELSE = "ELSE"
    COUT = "COUT"
    
    # Arithmetic Operators
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    MODULO = "MODULO"  # %
    
    # Relational Operators
    LESS = "LESS"
    GREATER = "GREATER"
    LESS_EQUAL = "LESS_EQUAL"
    GREATER_EQUAL = "GREATER_EQUAL"
    EQUAL = "EQUAL"
    EQUAL_EQUAL = "EQUAL_EQUAL"
    ASSIGN = "ASSIGN"
    INCREMENT = "INCREMENT"
    DECREMENT = "DECREMENT"
    
    # Logical Operators
    LOGICAL_AND = "LOGICAL_AND"  # &&
    LOGICAL_OR = "LOGICAL_OR"    # ||
    LOGICAL_NOT = "LOGICAL_NOT"  # !
    
    # Bitwise Operators
    BITWISE_AND = "BITWISE_AND"  # &
    BITWISE_OR = "BITWISE_OR"    # |
    BITWISE_XOR = "BITWISE_XOR"  # ^
    BITWISE_NOT = "BITWISE_NOT"  # ~
    LEFT_SHIFT = "LEFT_SHIFT"    # <<
    RIGHT_SHIFT = "RIGHT_SHIFT"  # >>
    
    # Delimiters
    LEFT_PAREN = "LEFT_PAREN"
    RIGHT_PAREN = "RIGHT_PAREN"
    LEFT_BRACE = "LEFT_BRACE"
    RIGHT_BRACE = "RIGHT_BRACE"
    LEFT_BRACKET = "LEFT_BRACKET"  # [
    RIGHT_BRACKET = "RIGHT_BRACKET" # ]
    COMMA = "COMMA"              # ,
    SEMICOLON = "SEMICOLON"
    SINGLE_QUOTE = "SINGLE_QUOTE"  # ' for char literals
    
    # Literals
    IDENTIFIER = "IDENTIFIER"
    INTEGER = "INTEGER"
    FLOAT_LITERAL = "FLOAT_LITERAL"
    CHAR_LITERAL = "CHAR_LITERAL"
    STRING_LITERAL = "STRING_LITERAL"
    BOOLEAN_LITERAL = "BOOLEAN_LITERAL"
    
    # Special
    EOF = "EOF"
    NEWLINE = "NEWLINE"


class Token:
    """Represents a token."""
    
    def __init__(self, token_type: TokenType, value: str, line: int, column: int):
        self.type = token_type
        self.value = value
        self.line = line
        self.column = column
    
    def __repr__(self):
        return f"Token({self.type.value}, '{self.value}', line={self.line})"


class LexerError(Exception):
    """Exception raised during lexing."""
    
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"LexerError at line {line}, column {column}: {message}")


class Lexer:
    """Lexer for C++-like syntax."""
    
    # Keywords mapping
    KEYWORDS = {
        'int': TokenType.INT,
        'float': TokenType.FLOAT,
        'char': TokenType.CHAR,
        'bool': TokenType.BOOL,
        'true': TokenType.TRUE,
        'false': TokenType.FALSE,
        'main': TokenType.MAIN,
        'for': TokenType.FOR,
        'while': TokenType.WHILE,
        'if': TokenType.IF,
        'else': TokenType.ELSE,
        'cout': TokenType.COUT,
    }
    
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
    
    def current_char(self) -> Optional[str]:
        """Get current character."""
        if self.pos >= len(self.source):
            return None
        return self.source[self.pos]
    
    def peek_char(self, offset: int = 1) -> Optional[str]:
        """Peek ahead at character."""
        pos = self.pos + offset
        if pos >= len(self.source):
            return None
        return self.source[pos]
    
    def advance(self) -> Optional[str]:
        """Move to next character."""
        if self.pos >= len(self.source):
            return None
        
        char = self.source[self.pos]
        self.pos += 1
        
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        
        return char
    
    def skip_whitespace(self):
        """Skip whitespace characters."""
        while self.current_char() and self.current_char() in ' \t\r':
            self.advance()
    
    def skip_comment(self):
        """Skip single-line comments (//)."""
        if self.current_char() == '/' and self.peek_char() == '/':
            while self.current_char() and self.current_char() != '\n':
                self.advance()
    
    def read_integer(self) -> str:
        """Read an integer literal."""
        start_pos = self.pos
        while self.current_char() and self.current_char().isdigit():
            self.advance()
        return self.source[start_pos:self.pos]
    
    def read_float(self) -> str:
        """Read a float literal (e.g., 3.14, 0.5)."""
        start_pos = self.pos
        # Read integer part
        while self.current_char() and self.current_char().isdigit():
            self.advance()
        # Read decimal point
        if self.current_char() == '.':
            self.advance()
            # Read fractional part
            while self.current_char() and self.current_char().isdigit():
                self.advance()
        return self.source[start_pos:self.pos]
    
    def read_char_literal(self) -> str:
        """Read a char literal (e.g., 'a', 'b')."""
        if self.current_char() != "'":
            raise LexerError("Expected single quote for character literal", self.line, self.column)
        
        self.advance()  # consume opening quote
        char_value = None
        
        # Read the character (handle escape sequences)
        if self.current_char() == '\\':
            self.advance()
            if self.current_char():
                esc_char = self.current_char()
                self.advance()
                # Handle escape sequences
                escape_map = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', "'": "'"}
                char_value = escape_map.get(esc_char, esc_char)
        elif self.current_char() and self.current_char() != "'":
            char_value = self.current_char()
            self.advance()  # consume the character
        
        # Consume closing quote
        if self.current_char() == "'":
            self.advance()
            return char_value if char_value is not None else ''
        else:
            raise LexerError("Unterminated character literal - missing closing quote", self.line, self.column)

    def read_string_literal(self) -> str:
        """Read a string literal (e.g., "hello world")."""
        if self.current_char() != '"':
            raise LexerError("Expected double quote for string literal", self.line, self.column)
        
        self.advance()  # consume opening quote
        string_value = ""
        
        while self.current_char() and self.current_char() != '"':
            # Handle escape sequences
            if self.current_char() == '\\':
                self.advance()
                if self.current_char():
                    esc_char = self.current_char()
                    self.advance()
                    escape_map = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', '"': '"'}
                    string_value += escape_map.get(esc_char, esc_char)
            else:
                string_value += self.current_char()
                self.advance()
        
        # Consume closing quote
        if self.current_char() == '"':
            self.advance()
            return string_value
        else:
            raise LexerError("Unterminated string literal - missing closing quote", self.line, self.column)
    
    def read_identifier(self) -> str:
        """Read an identifier or keyword."""
        start_pos = self.pos
        while (self.current_char() and 
               (self.current_char().isalnum() or self.current_char() == '_')):
            self.advance()
        return self.source[start_pos:self.pos]
    
    def tokenize(self) -> List[Token]:
        """Tokenize the source code."""
        self.tokens = []
        
        while self.pos < len(self.source):
            # Skip whitespace
            if self.current_char() in ' \t\r':
                self.skip_whitespace()
                continue
            
            # Skip comments
            if self.current_char() == '/' and self.peek_char() == '/':
                self.skip_comment()
                continue
            
            # Skip newlines (but track line numbers)
            if self.current_char() == '\n':
                self.advance()
                continue
            
            start_line = self.line
            start_col = self.column
            
            char = self.current_char()
            
            # Single character tokens
            if char == '(':
                self.tokens.append(Token(TokenType.LEFT_PAREN, '(', start_line, start_col))
                self.advance()
            elif char == ')':
                self.tokens.append(Token(TokenType.RIGHT_PAREN, ')', start_line, start_col))
                self.advance()
            elif char == '{':
                self.tokens.append(Token(TokenType.LEFT_BRACE, '{', start_line, start_col))
                self.advance()
            elif char == '}':
                self.tokens.append(Token(TokenType.RIGHT_BRACE, '}', start_line, start_col))
                self.advance()
            elif char == '[':
                self.tokens.append(Token(TokenType.LEFT_BRACKET, '[', start_line, start_col))
                self.advance()
            elif char == ']':
                self.tokens.append(Token(TokenType.RIGHT_BRACKET, ']', start_line, start_col))
                self.advance()
            elif char == ',':
                self.tokens.append(Token(TokenType.COMMA, ',', start_line, start_col))
                self.advance()
            elif char == ';':
                self.tokens.append(Token(TokenType.SEMICOLON, ';', start_line, start_col))
                self.advance()
            elif char == '+':
                if self.peek_char() == '+':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.INCREMENT, '++', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.PLUS, '+', start_line, start_col))
                    self.advance()
            elif char == '-':
                if self.peek_char() == '-':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.DECREMENT, '--', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.MINUS, '-', start_line, start_col))
                    self.advance()
            elif char == '*':
                self.tokens.append(Token(TokenType.MULTIPLY, '*', start_line, start_col))
                self.advance()
            elif char == '/':
                self.tokens.append(Token(TokenType.DIVIDE, '/', start_line, start_col))
                self.advance()
            elif char == '=':
                if self.peek_char() == '=':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.EQUAL_EQUAL, '==', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.ASSIGN, '=', start_line, start_col))
                    self.advance()
            elif char == '%':
                self.tokens.append(Token(TokenType.MODULO, '%', start_line, start_col))
                self.advance()
            elif char == '&':
                if self.peek_char() == '&':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.LOGICAL_AND, '&&', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.BITWISE_AND, '&', start_line, start_col))
                    self.advance()
            elif char == '|':
                if self.peek_char() == '|':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.LOGICAL_OR, '||', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.BITWISE_OR, '|', start_line, start_col))
                    self.advance()
            elif char == '^':
                self.tokens.append(Token(TokenType.BITWISE_XOR, '^', start_line, start_col))
                self.advance()
            elif char == '~':
                self.tokens.append(Token(TokenType.BITWISE_NOT, '~', start_line, start_col))
                self.advance()
            elif char == '!':
                self.tokens.append(Token(TokenType.LOGICAL_NOT, '!', start_line, start_col))
                self.advance()
            elif char == '<':
                if self.peek_char() == '<':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.LEFT_SHIFT, '<<', start_line, start_col))
                elif self.peek_char() == '=':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.LESS_EQUAL, '<=', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.LESS, '<', start_line, start_col))
                    self.advance()
            elif char == '>':
                if self.peek_char() == '>':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.RIGHT_SHIFT, '>>', start_line, start_col))
                elif self.peek_char() == '=':
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.GREATER_EQUAL, '>=', start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.GREATER, '>', start_line, start_col))
                    self.advance()
            elif char == "'":
                # Character literal
                char_value = self.read_char_literal()
                self.tokens.append(Token(TokenType.CHAR_LITERAL, char_value, start_line, start_col))
            elif char == '"':
                # String literal
                string_value = self.read_string_literal()
                self.tokens.append(Token(TokenType.STRING_LITERAL, string_value, start_line, start_col))
            elif char.isdigit():
                # Could be integer or float
                # Peek ahead to see if there's a decimal point
                num_str = self.read_float()
                if '.' in num_str:
                    self.tokens.append(Token(TokenType.FLOAT_LITERAL, num_str, start_line, start_col))
                else:
                    self.tokens.append(Token(TokenType.INTEGER, num_str, start_line, start_col))
            elif char.isalpha() or char == '_':
                value = self.read_identifier()
                token_type = self.KEYWORDS.get(value, TokenType.IDENTIFIER)
                # Check if it's a boolean literal
                if token_type == TokenType.TRUE:
                    self.tokens.append(Token(TokenType.BOOLEAN_LITERAL, "true", start_line, start_col))
                elif token_type == TokenType.FALSE:
                    self.tokens.append(Token(TokenType.BOOLEAN_LITERAL, "false", start_line, start_col))
                else:
                    self.tokens.append(Token(token_type, value, start_line, start_col))
            else:
                # Better error message for invalid characters
                invalid_chars = ['#', '$', '@', '`', '?', '\\']
                if char in invalid_chars:
                    raise LexerError(
                        f"Invalid character '{char}' found. This character is not supported in C++ code. "
                        f"Did you mean to use a different symbol?",
                        self.line, self.column
                    )
                else:
                    raise LexerError(
                        f"Unexpected character '{char}' (ASCII {ord(char)}). "
                        f"This character is not valid in C++ code.",
                        self.line, self.column
                    )
        
        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, '', self.line, self.column))
        return self.tokens

