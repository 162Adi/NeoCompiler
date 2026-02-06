"""
Abstract Syntax Tree (AST) nodes for the mini C++ compiler.
"""

from enum import Enum
from typing import List, Optional, Any


class NodeType(Enum):
    """Types of AST nodes."""
    PROGRAM = "PROGRAM"
    MAIN_FUNCTION = "MAIN_FUNCTION"
    FOR_LOOP = "FOR_LOOP"
    WHILE_LOOP = "WHILE_LOOP"
    IF_STATEMENT = "IF_STATEMENT"
    VARIABLE_DECL = "VARIABLE_DECL"
    ASSIGNMENT = "ASSIGNMENT"
    EXPRESSION = "EXPRESSION"
    BINARY_OP = "BINARY_OP"
    UNARY_OP = "UNARY_OP"
    VARIABLE = "VARIABLE"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    CHAR = "CHAR"
    BOOLEAN = "BOOLEAN"
    COUT = "COUT"
    BLOCK = "BLOCK"
    ARRAY_DECL = "ARRAY_DECL"
    ARRAY_ACCESS = "ARRAY_ACCESS"
    ARRAY_ASSIGNMENT = "ARRAY_ASSIGNMENT"
    STRING = "STRING"


class ASTNode:
    """Base class for all AST nodes."""
    
    def __init__(self, node_type: NodeType, line: int = 0):
        self.type = node_type
        self.line = line
    
    def __repr__(self):
        return f"{self.type.value}(line={self.line})"


class ProgramNode(ASTNode):
    """Root node representing the entire program."""
    
    def __init__(self, main_function: 'MainFunctionNode', line: int = 0):
        super().__init__(NodeType.PROGRAM, line)
        self.main_function = main_function
    
    def __repr__(self):
        return f"Program({self.main_function})"


class MainFunctionNode(ASTNode):
    """Represents int main() function."""
    
    def __init__(self, body: 'BlockNode', line: int = 0):
        super().__init__(NodeType.MAIN_FUNCTION, line)
        self.body = body
    
    def __repr__(self):
        return f"MainFunction({self.body})"


class BlockNode(ASTNode):
    """Represents a block of statements."""
    
    def __init__(self, statements: List[ASTNode], line: int = 0):
        super().__init__(NodeType.BLOCK, line)
        self.statements = statements
    
    def __repr__(self):
        return f"Block({len(self.statements)} statements)"


class ForLoopNode(ASTNode):
    """Represents a for loop: for(init; condition; update) { body }"""
    
    def __init__(self, init: Optional[ASTNode], condition: Optional[ASTNode],
                 update: Optional[ASTNode], body: BlockNode, line: int = 0):
        super().__init__(NodeType.FOR_LOOP, line)
        self.init = init
        self.condition = condition
        self.update = update
        self.body = body
    
    def __repr__(self):
        return f"ForLoop(init={self.init}, condition={self.condition}, update={self.update})"


class WhileLoopNode(ASTNode):
    """Represents a while loop: while(condition) { body }"""
    
    def __init__(self, condition: ASTNode, body: BlockNode, line: int = 0):
        super().__init__(NodeType.WHILE_LOOP, line)
        self.condition = condition
        self.body = body
    
    def __repr__(self):
        return f"WhileLoop(condition={self.condition})"


class IfNode(ASTNode):
    """Represents an if statement: if(condition) { body } else { else_body }"""
    
    def __init__(self, condition: ASTNode, body: BlockNode, else_body: Optional[BlockNode] = None, line: int = 0):
        super().__init__(NodeType.IF_STATEMENT, line)
        self.condition = condition
        self.body = body
        self.else_body = else_body
    
    def __repr__(self):
        return f"If(condition={self.condition}, else={self.else_body is not None})"


class VariableDeclNode(ASTNode):
    """Represents variable declaration: int x = value; or float y = 3.14;"""
    
    def __init__(self, var_type: str, name: str, value: Optional[ASTNode] = None, line: int = 0):
        super().__init__(NodeType.VARIABLE_DECL, line)
        self.var_type = var_type  # 'int', 'float', 'char', 'bool'
        self.name = name
        self.value = value
    
    def __repr__(self):
        return f"VariableDecl({self.var_type} {self.name} = {self.value})"


class AssignmentNode(ASTNode):
    """Represents assignment: x = value;"""
    
    def __init__(self, name: str, value: ASTNode, line: int = 0):
        super().__init__(NodeType.ASSIGNMENT, line)
        self.name = name
        self.value = value
    
    def __repr__(self):
        return f"Assignment({self.name} = {self.value})"


class BinaryOpNode(ASTNode):
    """Represents binary operations: +, -, *, /, <, >, <=, >=, =="""
    
    def __init__(self, operator: str, left: ASTNode, right: ASTNode, line: int = 0):
        super().__init__(NodeType.BINARY_OP, line)
        self.operator = operator
        self.left = left
        self.right = right
    
    def __repr__(self):
        return f"BinaryOp({self.left} {self.operator} {self.right})"


class VariableNode(ASTNode):
    """Represents a variable reference."""
    
    def __init__(self, name: str, line: int = 0):
        super().__init__(NodeType.VARIABLE, line)
        self.name = name
    
    def __repr__(self):
        return f"Variable({self.name})"


class IntegerNode(ASTNode):
    """Represents an integer literal."""
    
    def __init__(self, value: int, line: int = 0):
        super().__init__(NodeType.INTEGER, line)
        self.value = value
    
    def __repr__(self):
        return f"Integer({self.value})"


class FloatNode(ASTNode):
    """Represents a float literal."""
    
    def __init__(self, value: float, line: int = 0):
        super().__init__(NodeType.FLOAT, line)
        self.value = value
    
    def __repr__(self):
        return f"Float({self.value})"


class CharNode(ASTNode):
    """Represents a character literal."""
    
    def __init__(self, value: str, line: int = 0):
        super().__init__(NodeType.CHAR, line)
        self.value = value  # Single character string
    
    def __repr__(self):
        return f"Char('{self.value}')"


class BooleanNode(ASTNode):
    """Represents a boolean literal."""
    
    def __init__(self, value: bool, line: int = 0):
        super().__init__(NodeType.BOOLEAN, line)
        self.value = value
    
    def __repr__(self):
        return f"Boolean({self.value})"


class StringNode(ASTNode):
    """Node representing a string literal."""
    
    def __init__(self, value: str, line: int = 0):
        super().__init__(NodeType.STRING, line)
        self.value = value

    def __repr__(self):
        return f"String(\"{self.value}\")"


class CoutNode(ASTNode):
    """Represents cout << variable;"""
    
    def __init__(self, expression: ASTNode, line: int = 0):
        super().__init__(NodeType.COUT, line)
        self.expression = expression
    
    def __repr__(self):
        return f"Cout({self.expression})"


class ArrayDeclNode(ASTNode):
    """Represents array declaration: int arr[5]; or int arr[] = {1, 2};"""
    
    def __init__(self, var_type: str, name: str, size: Optional[ASTNode] = None, 
                 elements: Optional[List[ASTNode]] = None, line: int = 0):
        super().__init__(NodeType.ARRAY_DECL, line)
        self.var_type = var_type
        self.name = name
        self.size = size
        self.elements = elements
    
    def __repr__(self):
        return f"ArrayDecl({self.var_type} {self.name}[{self.size}] = {self.elements})"


class ArrayAccessNode(ASTNode):
    """Represents array access: arr[i]"""
    
    def __init__(self, name: str, index: ASTNode, line: int = 0):
        super().__init__(NodeType.ARRAY_ACCESS, line)
        self.name = name
        self.index = index
    
    def __repr__(self):
        return f"ArrayAccess({self.name}[{self.index}])"


class ArrayAssignmentNode(ASTNode):
    """Represents array assignment: arr[i] = value;"""
    
    def __init__(self, name: str, index: ASTNode, value: ASTNode, line: int = 0):
        super().__init__(NodeType.ARRAY_ASSIGNMENT, line)
        self.name = name
        self.index = index
        self.value = value
    
    def __repr__(self):
        return f"ArrayAssignment({self.name}[{self.index}] = {self.value})"
