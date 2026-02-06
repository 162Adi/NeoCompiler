"""
Interpreter/Executor for the mini C++ compiler.
Executes the AST and produces output.
"""

from typing import Dict, List, Optional, Union, Tuple
from .ast import (
    ASTNode, ProgramNode, MainFunctionNode, BlockNode,
    ForLoopNode, WhileLoopNode, IfNode, VariableDeclNode, AssignmentNode,
    BinaryOpNode, VariableNode, IntegerNode, FloatNode, CharNode, BooleanNode, CoutNode, NodeType,
    ArrayDeclNode, ArrayAccessNode, ArrayAssignmentNode, StringNode
)


class RuntimeError(Exception):
    """Exception raised during execution."""
    
    def __init__(self, message: str, line: int):
        self.message = message
        self.line = line
        super().__init__(f"RuntimeError at line {line}: {message}")


class Interpreter:
    """Interpreter for executing the AST."""
    
    def __init__(self):
        self.variables: Dict[str, Tuple[str, Union[int, float, str, bool]]] = {}  # name -> (type, value)
        self.output: List[str] = []
        self.max_iterations = 10000  # Prevent infinite loops
    
    def execute(self, node: ASTNode) -> str:
        """Execute the AST and return output."""
        self.variables = {}
        self.output = []
        
        if isinstance(node, ProgramNode):
            self.execute_program(node)
        else:
            raise RuntimeError(f"Unexpected node type: {type(node)}", 0)
        
        return " ".join(self.output) if self.output else ""
    
    def execute_program(self, node: ProgramNode):
        """Execute the program."""
        self.execute_main_function(node.main_function)
    
    def execute_main_function(self, node: MainFunctionNode):
        """Execute main function."""
        self.execute_block(node.body)
    
    def execute_block(self, node: BlockNode):
        """Execute a block of statements."""
        for statement in node.statements:
            self.execute_statement(statement)
    
    def execute_statement(self, node: ASTNode):
        """Execute a statement."""
        if isinstance(node, VariableDeclNode):
            self.execute_variable_declaration(node)
        elif isinstance(node, ArrayDeclNode):
            self.execute_array_declaration(node)
        elif isinstance(node, AssignmentNode):
            self.execute_assignment(node)
        elif isinstance(node, ArrayAssignmentNode):
            self.execute_array_assignment(node)
        elif isinstance(node, ForLoopNode):
            self.execute_for_loop(node)
        elif isinstance(node, WhileLoopNode):
            self.execute_while_loop(node)
        elif isinstance(node, IfNode):
            self.execute_if_statement(node)
        elif isinstance(node, CoutNode):
            self.execute_cout(node)
        elif isinstance(node, BinaryOpNode):
            # Expression statement (like i++)
            self.evaluate_expression(node)
        elif isinstance(node, VariableNode):
            # Standalone variable reference (no-op)
            pass
        elif isinstance(node, (IntegerNode, FloatNode, CharNode, BooleanNode)):
            pass  # No execution needed for literals
        elif isinstance(node, ArrayAccessNode):
            self.evaluate_expression(node)
    
    def execute_variable_declaration(self, node: VariableDeclNode):
        """Execute variable declaration."""
        if node.value:
            value = self.evaluate_expression(node.value)
            self.variables[node.name] = (node.var_type, value)
        else:
            # Default values based on type
            defaults = {
                "int": 0,
                "float": 0.0,
                "char": '\0',
                "bool": False
            }
            default_value = defaults.get(node.var_type, 0)
            self.variables[node.name] = (node.var_type, default_value)
    
    def execute_assignment(self, node: AssignmentNode):
        """Execute assignment."""
        if node.name not in self.variables:
            raise RuntimeError(f"Variable '{node.name}' not found", node.line)
        
        var_type, _ = self.variables[node.name]
        value = self.evaluate_expression(node.value)
        self.variables[node.name] = (var_type, value)
    
    def execute_for_loop(self, node: ForLoopNode):
        """Execute for loop."""
        # Execute initialization
        if node.init:
            if isinstance(node.init, VariableDeclNode):
                self.execute_variable_declaration(node.init)
            elif isinstance(node.init, AssignmentNode):
                self.execute_assignment(node.init)
            else:
                self.evaluate_expression(node.init)
        
        iterations = 0
        
        # Execute loop body
        while True:
            # Check condition
            if node.condition:
                condition_value = self.evaluate_expression(node.condition)
                if not self._convert_to_bool(condition_value):
                    break
            
            # Prevent infinite loops
            iterations += 1
            if iterations > self.max_iterations:
                raise RuntimeError(
                    f"Loop exceeded maximum iterations ({self.max_iterations}). "
                    f"This might be an infinite loop.",
                    node.line
                )
            
            # Execute body
            self.execute_block(node.body)
            
            # Execute update
            if node.update:
                self.evaluate_expression(node.update)
            
            # If no condition, break after one iteration (unusual but handle it)
            if not node.condition:
                break
    
    def execute_while_loop(self, node: WhileLoopNode):
        """Execute while loop."""
        iterations = 0
        
        while True:
            # Check condition
            condition_value = self.evaluate_expression(node.condition)
            if not self._convert_to_bool(condition_value):
                break
            
            # Prevent infinite loops
            iterations += 1
            if iterations > self.max_iterations:
                raise RuntimeError(
                    f"Loop exceeded maximum iterations ({self.max_iterations}). "
                    f"This might be an infinite loop.",
                    node.line
                )
            
            # Execute body
            self.execute_block(node.body)
    
    def execute_if_statement(self, node: IfNode):
        """Execute if statement."""
        condition_value = self.evaluate_expression(node.condition)
        
        if self._convert_to_bool(condition_value):
            # Execute if body
            self.execute_block(node.body)
        elif node.else_body:
            # Execute else body
            self.execute_block(node.else_body)
    
    def execute_cout(self, node: CoutNode):
        """Execute cout statement."""
        value = self.evaluate_expression(node.expression)
        self.output.append(str(value))
    
    def evaluate_expression(self, node: ASTNode) -> Union[int, float, str, bool]:
        """Evaluate an expression and return its value."""
        if isinstance(node, VariableNode):
            if node.name not in self.variables:
                raise RuntimeError(f"Variable '{node.name}' not found", node.line)
            _, value = self.variables[node.name]
            return value
        elif isinstance(node, IntegerNode):
            return node.value
        elif isinstance(node, FloatNode):
            return node.value
        elif isinstance(node, CharNode):
            return node.value
        elif isinstance(node, BooleanNode):
            return node.value
        elif isinstance(node, StringNode):
            return node.value
        elif isinstance(node, BinaryOpNode):
            return self.evaluate_binary_op(node)
        elif isinstance(node, ArrayAccessNode):
            return self.evaluate_array_access(node)
        else:
            raise RuntimeError(f"Unexpected expression type: {type(node)}", 
                            getattr(node, 'line', 0))
    
    def _convert_to_number(self, value: Union[int, float, str, bool]) -> Union[int, float]:
        """Convert value to number for arithmetic operations."""
        if isinstance(value, (int, float)):
            return value
        elif isinstance(value, str):
            if len(value) == 1:
                return ord(value)  # Convert char to ASCII value
            # For strings, we can't easily convert to number unless we want pointer logic (not implemented)
            # Just return 0 to avoid crash, or raise error. 
            # In C++, string + int is pointer arithmetic or undefined if literals.
            return 0
        elif isinstance(value, bool):
            return 1 if value else 0
        return 0
    
    def _convert_to_bool(self, value: Union[int, float, str, bool]) -> bool:
        """Convert value to boolean."""
        if isinstance(value, bool):
            return value
        elif isinstance(value, (int, float)):
            return value != 0
        elif isinstance(value, str):
            return len(value) > 0 and value != '\0'
        return False
    
    def evaluate_binary_op(self, node: BinaryOpNode) -> Union[int, float, str, bool]:
        """Evaluate a binary operation with type handling."""
        # Handle unary operators first
        if node.operator == '!':
            # Logical NOT - right is dummy, evaluate left
            left = self.evaluate_expression(node.left)
            return not self._convert_to_bool(left)
        elif node.operator == '~':
            # Bitwise NOT - right is dummy, evaluate left
            left = self.evaluate_expression(node.left)
            left_num = self._convert_to_number(left)
            if isinstance(left, float):
                return float(~int(left_num))
            return ~int(left_num)
        
        # Binary operators
        left = self.evaluate_expression(node.left)
        right = self.evaluate_expression(node.right)
        
        op = node.operator
        
        # Arithmetic operators (promote to float if either is float)
        if op == '+':
            if isinstance(left, float) or isinstance(right, float):
                return float(self._convert_to_number(left)) + float(self._convert_to_number(right))
            elif isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)  # String concatenation
            return self._convert_to_number(left) + self._convert_to_number(right)
        elif op == '-':
            result = float(self._convert_to_number(left)) - float(self._convert_to_number(right))
            return result if (isinstance(left, float) or isinstance(right, float)) else int(result)
        elif op == '*':
            result = float(self._convert_to_number(left)) * float(self._convert_to_number(right))
            return result if (isinstance(left, float) or isinstance(right, float)) else int(result)
        elif op == '/':
            right_num = self._convert_to_number(right)
            if right_num == 0:
                raise RuntimeError("Division by zero", node.line)
            result = float(self._convert_to_number(left)) / float(right_num)
            return result if (isinstance(left, float) or isinstance(right, float)) else int(result)
        elif op == '%':
            right_num = self._convert_to_number(right)
            if right_num == 0:
                raise RuntimeError("Modulo by zero", node.line)
            result = float(self._convert_to_number(left)) % float(right_num)
            return result if (isinstance(left, float) or isinstance(right, float)) else int(result)
        
        # Relational operators (return bool)
        elif op == '<':
            return self._convert_to_number(left) < self._convert_to_number(right)
        elif op == '>':
            return self._convert_to_number(left) > self._convert_to_number(right)
        elif op == '<=':
            return self._convert_to_number(left) <= self._convert_to_number(right)
        elif op == '>=':
            return self._convert_to_number(left) >= self._convert_to_number(right)
        elif op == '==':
            return left == right
        
        # Logical operators (return bool)
        elif op == '&&':
            return self._convert_to_bool(left) and self._convert_to_bool(right)
        elif op == '||':
            return self._convert_to_bool(left) or self._convert_to_bool(right)
        
        # Bitwise operators (only for integers)
        elif op == '&':
            return int(self._convert_to_number(left)) & int(self._convert_to_number(right))
        elif op == '|':
            return int(self._convert_to_number(left)) | int(self._convert_to_number(right))
        elif op == '^':
            return int(self._convert_to_number(left)) ^ int(self._convert_to_number(right))
        elif op == '<<':
            return int(self._convert_to_number(left)) << int(self._convert_to_number(right))
        elif op == '>>':
            return int(self._convert_to_number(left)) >> int(self._convert_to_number(right))
        
        # Increment/decrement
        elif op == '++':
            # Handle ++variable or variable++
            if isinstance(node.left, VariableNode):
                var_name = node.left.name
                if var_name not in self.variables:
                    raise RuntimeError(f"Variable '{var_name}' not found", node.line)
                var_type, var_value = self.variables[var_name]
                if var_type == "float":
                    new_value = float(self._convert_to_number(var_value)) + 1.0
                else:
                    new_value = self._convert_to_number(var_value) + 1
                self.variables[var_name] = (var_type, new_value)
                return new_value
            else:
                # Postfix increment
                return self._convert_to_number(left) + 1
        elif op == '--':
            # Handle --variable or variable--
            if isinstance(node.left, VariableNode):
                var_name = node.left.name
                if var_name not in self.variables:
                    raise RuntimeError(f"Variable '{var_name}' not found", node.line)
                var_type, var_value = self.variables[var_name]
                if var_type == "float":
                    new_value = float(self._convert_to_number(var_value)) - 1.0
                else:
                    new_value = self._convert_to_number(var_value) - 1
                self.variables[var_name] = (var_type, new_value)
                return new_value
            else:
                # Postfix decrement
                return self._convert_to_number(left) - 1
        else:
            raise RuntimeError(f"Unknown operator: {op}", node.line)

    def execute_array_declaration(self, node: ArrayDeclNode):
        """Execute array declaration."""
        # Determine size
        size = 0
        if node.size:
            size_val = self.evaluate_expression(node.size)
            size = int(self._convert_to_number(size_val))
        elif node.elements:
            size = len(node.elements)
        else:
            raise RuntimeError("Array size must be specified or inferred from initialization", node.line)
        
        if size < 0:
            raise RuntimeError("Array size cannot be negative", node.line)
            
        # Default value
        defaults = {
            "int": 0,
            "float": 0.0,
            "char": '\0',
            "bool": False
        }
        default_value = defaults.get(node.var_type, 0)
        
        # Initialize array
        array_data = [default_value] * size
        
        # Handle initialization list
        if node.elements:
            if len(node.elements) > size:
                raise RuntimeError(f"Too many initializers for array of size {size}", node.line)
            
            for i, element in enumerate(node.elements):
                val = self.evaluate_expression(element)
                array_data[i] = val
        
        # Store in variables
        self.variables[node.name] = (f"{node.var_type}[]", array_data)
        
    def execute_array_assignment(self, node: ArrayAssignmentNode):
        """Execute array assignment."""
        if node.name not in self.variables:
            raise RuntimeError(f"Variable '{node.name}' not found", node.line)
        
        var_type, array_data = self.variables[node.name]
        
        if not isinstance(array_data, list):
            raise RuntimeError(f"Variable '{node.name}' is not an array", node.line)
        
        index_val = self.evaluate_expression(node.index)
        index = int(self._convert_to_number(index_val))
        
        if index < 0 or index >= len(array_data):
            raise RuntimeError(f"Array index {index} out of bounds (size {len(array_data)})", node.line)
        
        value = self.evaluate_expression(node.value)
        array_data[index] = value
        
        # Update variable (lists are mutable so this technically isn't needed but good for consistency)
        self.variables[node.name] = (var_type, array_data)

    def evaluate_array_access(self, node: ArrayAccessNode):
        """Evaluate array access."""
        if node.name not in self.variables:
            raise RuntimeError(f"Variable '{node.name}' not found", node.line)
        
        _, array_data = self.variables[node.name]
        
        if not isinstance(array_data, list):
            raise RuntimeError(f"Variable '{node.name}' is not an array", node.line)
        
        index_val = self.evaluate_expression(node.index)
        index = int(self._convert_to_number(index_val))
        
        if index < 0 or index >= len(array_data):
            raise RuntimeError(f"Array index {index} out of bounds (size {len(array_data)})", node.line)
        
        return array_data[index]

