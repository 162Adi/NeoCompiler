"""
Semantic Analyzer for the mini C++ compiler.
Performs type checking, variable tracking, and detects semantic errors.
"""

from typing import Dict, Set, Optional, Tuple
from .ast import (
    ASTNode, ProgramNode, MainFunctionNode, BlockNode,
    ForLoopNode, WhileLoopNode, IfNode, VariableDeclNode, AssignmentNode,
    BinaryOpNode, VariableNode, IntegerNode, FloatNode, CharNode, BooleanNode, CoutNode, NodeType,
    ArrayDeclNode, ArrayAccessNode, ArrayAssignmentNode, StringNode
)


class SemanticError(Exception):
    """Exception raised during semantic analysis."""
    
    def __init__(self, message: str, line: int):
        self.message = message
        self.line = line
        super().__init__(f"SemanticError at line {line}: {message}")


class SemanticAnalyzer:
    """Semantic analyzer for type checking and variable tracking."""
    
    def __init__(self):
        self.variables: Dict[str, Tuple[str, bool]] = {}  # name -> (type, is_initialized)
        self.current_scope_variables: Set[str] = set()
    
    def analyze(self, node: ASTNode) -> None:
        """Analyze the AST for semantic errors."""
        if isinstance(node, ProgramNode):
            self.analyze_program(node)
        else:
            raise SemanticError(f"Unexpected node type: {type(node)}", 0)
    
    def analyze_program(self, node: ProgramNode):
        """Analyze the program."""
        self.variables = {}
        self.current_scope_variables = set()
        self.analyze_main_function(node.main_function)
    
    def analyze_main_function(self, node: MainFunctionNode):
        """Analyze main function."""
        self.analyze_block(node.body)
    
    def analyze_block(self, node: BlockNode):
        """Analyze a block of statements."""
        for statement in node.statements:
            self.analyze_statement(statement)
    
    def analyze_statement(self, node: ASTNode):
        """Analyze a statement."""
        if isinstance(node, VariableDeclNode):
            self.analyze_variable_declaration(node)
        elif isinstance(node, ArrayDeclNode):
            self.analyze_array_declaration(node)
        elif isinstance(node, AssignmentNode):
            self.analyze_assignment(node)
        elif isinstance(node, ArrayAssignmentNode):
            self.analyze_array_assignment(node)
        elif isinstance(node, ForLoopNode):
            self.analyze_for_loop(node)
        elif isinstance(node, WhileLoopNode):
            self.analyze_while_loop(node)
        elif isinstance(node, IfNode):
            self.analyze_if_statement(node)
        elif isinstance(node, CoutNode):
            self.analyze_cout(node)
        elif isinstance(node, BinaryOpNode):
            # Expression statement (like i++)
            self.analyze_expression(node)
        elif isinstance(node, VariableNode):
            # Standalone variable reference
            self.check_variable_initialized(node.name, node.line)
        elif isinstance(node, (IntegerNode, FloatNode, CharNode, BooleanNode, StringNode)):
            pass  # No analysis needed for literals
        elif isinstance(node, ArrayAccessNode):
            self.analyze_array_access(node)
        else:
            raise SemanticError(f"Unexpected statement type: {type(node)}", 
                              getattr(node, 'line', 0))
    
    def analyze_variable_declaration(self, node: VariableDeclNode):
        """Analyze variable declaration."""
        if node.name in self.variables:
            raise SemanticError(
                f"Variable '{node.name}' is already declared in this scope.",
                node.line
            )
        
        if node.value:
            self.analyze_expression(node.value)
            self.variables[node.name] = (node.var_type, True)
        else:
            self.variables[node.name] = (node.var_type, False)
        
        self.current_scope_variables.add(node.name)
    
    def analyze_assignment(self, node: AssignmentNode):
        """Analyze assignment statement."""
        if node.name not in self.variables:
            raise SemanticError(
                f"Variable '{node.name}' is used before declaration. "
                f"Did you forget to declare it with 'int {node.name};'?",
                node.line
            )
        
        self.analyze_expression(node.value)
        self.variables[node.name] = True  # Mark as initialized
    
    def analyze_for_loop(self, node: ForLoopNode):
        """Analyze for loop."""
        # Save current scope
        saved_variables = self.variables.copy()
        saved_scope = self.current_scope_variables.copy()
        
        # Analyze init (may declare new variable)
        if node.init:
            if isinstance(node.init, VariableDeclNode):
                self.analyze_variable_declaration(node.init)
            elif isinstance(node.init, AssignmentNode):
                self.analyze_assignment(node.init)
            else:
                self.analyze_expression(node.init)
        
        # Analyze condition
        if node.condition:
            self.analyze_expression(node.condition)
            # Check for common mistake: assignment in condition
            if isinstance(node.condition, AssignmentNode):
                raise SemanticError(
                    f"Assignment '=' found in loop condition. "
                    f"Did you mean to use '==' for comparison?",
                    node.condition.line
                )
            elif isinstance(node.condition, BinaryOpNode) and node.condition.operator == '=':
                raise SemanticError(
                    f"Assignment '=' found in loop condition. "
                    f"Did you mean to use '==' for comparison?",
                    node.condition.line
                )
        
        # Analyze update
        if node.update:
            self.analyze_expression(node.update)
        
        # Analyze body
        self.analyze_block(node.body)
        
        # Restore scope (variables declared in for loop init are scoped to loop)
        self.variables = saved_variables
        self.current_scope_variables = saved_scope
    
    def analyze_while_loop(self, node: WhileLoopNode):
        """Analyze while loop."""
        # Analyze condition
        self.analyze_expression(node.condition)
        
        # Check for assignment in condition
        if isinstance(node.condition, AssignmentNode):
            raise SemanticError(
                f"Assignment '=' found in loop condition. "
                f"Did you mean to use '==' for comparison?",
                node.condition.line
            )
        elif isinstance(node.condition, BinaryOpNode) and node.condition.operator == '=':
            raise SemanticError(
                f"Assignment '=' found in loop condition. "
                f"Did you mean to use '==' for comparison?",
                node.condition.line
            )
        
        # Analyze body
        self.analyze_block(node.body)
    
    def analyze_if_statement(self, node: IfNode):
        """Analyze if statement."""
        # Analyze condition
        self.analyze_expression(node.condition)
        
        # Check for assignment in condition
        if isinstance(node.condition, AssignmentNode):
            raise SemanticError(
                f"Assignment '=' found in if condition. "
                f"Did you mean to use '==' for comparison?",
                node.condition.line
            )
        elif isinstance(node.condition, BinaryOpNode) and node.condition.operator == '=':
            raise SemanticError(
                f"Assignment '=' found in if condition. "
                f"Did you mean to use '==' for comparison?",
                node.condition.line
            )
        
        # Analyze if body
        self.analyze_block(node.body)
        
        # Analyze else body if present
        if node.else_body:
            self.analyze_block(node.else_body)
    
    def analyze_cout(self, node: CoutNode):
        """Analyze cout statement."""
        self.analyze_expression(node.expression)
    
    def analyze_expression(self, node: ASTNode):
        """Analyze an expression."""
        if isinstance(node, VariableNode):
            self.check_variable_initialized(node.name, node.line)
        elif isinstance(node, (IntegerNode, FloatNode, CharNode, BooleanNode, StringNode)):
            pass  # No analysis needed for literals
        elif isinstance(node, BinaryOpNode):
            self.analyze_binary_op(node)
        elif isinstance(node, ArrayAccessNode):
            self.analyze_array_access(node)
        else:
            raise SemanticError(f"Unexpected expression type: {type(node)}", 
                              getattr(node, 'line', 0))
    
    def analyze_binary_op(self, node: BinaryOpNode):
        """Analyze binary operation."""
        self.analyze_expression(node.left)
        self.analyze_expression(node.right)
    
    def check_variable_initialized(self, name: str, line: int):
        """Check if variable is declared and initialized."""
        if name not in self.variables:
            raise SemanticError(
                f"Variable '{name}' is used before declaration. "
                f"Did you forget to declare it with 'int {name};'?",
                line
            )
        
        # Note: We don't strictly require initialization for all uses
        # (e.g., reading uninitialized is a warning, but we'll allow it)
        # This is a simplified version

    def analyze_array_declaration(self, node: ArrayDeclNode):
        """Analyze array declaration."""
        if node.name in self.variables:
            raise SemanticError(
                f"Variable '{node.name}' is already declared in this scope.",
                node.line
            )
        
        # Analyze size
        if node.size:
            self.analyze_expression(node.size)
            # Ideal: check if size evaluates to > 0 if constant
        
        # Analyze elements
        if node.elements:
            for element in node.elements:
                self.analyze_expression(element)
        
        # Store as array type
        self.variables[node.name] = (f"{node.var_type}[]", True)
        self.current_scope_variables.add(node.name)

    def analyze_array_assignment(self, node: ArrayAssignmentNode):
        """Analyze array assignment."""
        if node.name not in self.variables:
            raise SemanticError(
                f"Variable '{node.name}' is used before declaration.",
                node.line
            )
        
        var_type, _ = self.variables[node.name]
        if not var_type.endswith("[]"):
            raise SemanticError(
                f"Variable '{node.name}' is not an array.",
                node.line
            )
        
        self.analyze_expression(node.index)
        self.analyze_expression(node.value)

    def analyze_array_access(self, node: ArrayAccessNode):
        """Analyze array access."""
        if node.name not in self.variables:
            raise SemanticError(
                f"Variable '{node.name}' is used before declaration.",
                node.line
            )
        
        var_type, _ = self.variables[node.name]
        if not var_type.endswith("[]"):
            raise SemanticError(
                f"Variable '{node.name}' is not an array.",
                node.line
            )
        
        self.analyze_expression(node.index)

