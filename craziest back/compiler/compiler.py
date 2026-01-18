"""
Main compiler interface that combines all compiler phases.
"""

from typing import Dict, Optional
from .lexer import Lexer, LexerError
from .parser import Parser, ParseError
from .semantic_analyzer import SemanticAnalyzer, SemanticError
from .interpreter import Interpreter, RuntimeError
from .ast import ProgramNode


class Compiler:
    """Main compiler class that orchestrates all phases."""
    
    def __init__(self):
        self.lexer = None
        self.parser = None
        self.analyzer = None
        self.interpreter = None
    
    def compile(self, source_code: str) -> Dict:
        """
        Compile and execute source code.
        
        Returns:
            Dict with 'status' ('success' or 'error') and either
            'output' (for success) or error details (for error).
        """
        try:
            # Phase 1: Lexical Analysis
            self.lexer = Lexer(source_code)
            tokens = self.lexer.tokenize()
            
            # Phase 2: Parsing
            self.parser = Parser(tokens)
            ast = self.parser.parse()
            
            # Phase 3: Semantic Analysis
            self.analyzer = SemanticAnalyzer()
            self.analyzer.analyze(ast)
            
            # Phase 4: Execution
            self.interpreter = Interpreter()
            output = self.interpreter.execute(ast)
            
            return {
                "status": "success",
                "output": output
            }
        
        except LexerError as e:
            return {
                "status": "error",
                "error_type": "lexer",
                "line": e.line,
                "column": e.column,
                "message": str(e)
            }
        
        except ParseError as e:
            return {
                "status": "error",
                "error_type": "parser",
                "line": e.line,
                "column": e.column,
                "message": str(e)
            }
        
        except SemanticError as e:
            return {
                "status": "error",
                "error_type": "semantic",
                "line": e.line,
                "message": str(e)
            }
        
        except RuntimeError as e:
            return {
                "status": "error",
                "error_type": "runtime",
                "line": e.line,
                "message": str(e)
            }
        
        except Exception as e:
            return {
                "status": "error",
                "error_type": "unknown",
                "line": 0,
                "message": f"Unexpected error: {str(e)}"
            }

