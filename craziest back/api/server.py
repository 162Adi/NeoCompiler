"""
REST API server for the mini C++ compiler.
Handles code compilation requests and returns results.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from compiler import Lexer, Parser, SemanticAnalyzer, Interpreter
from compiler.lexer import LexerError
from compiler.parser import ParseError
from compiler.semantic_analyzer import SemanticError
from compiler.interpreter import RuntimeError
from ai_explainer import AIErrorExplainer

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize AI error explainer
error_explainer = AIErrorExplainer()


@app.route('/compile', methods=['POST'])
def compile_code():
    """
    Compile and execute C++-like code.
    
    Request body:
    {
        "code": "int main() { ... }"
    }
    
    Response (success):
    {
        "status": "success",
        "output": "0 1 2 3 4"
    }
    
    Response (error):
    {
        "status": "error",
        "line": 3,
        "message": "Human-readable error explanation",
        "fix": "Suggested fix"
    }
    """
    try:
        data = request.get_json()
        if not data or 'code' not in data:
            return jsonify({
                "status": "error",
                "line": 0,
                "message": "No code provided in request.",
                "fix": "Please provide 'code' field in the request body."
            }), 400
        
        code = data['code']
        
        # Compiler pipeline
        try:
            # 1. Lexer
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            
            # 2. Parser
            parser = Parser(tokens)
            ast = parser.parse()
            
            # 3. Semantic Analyzer
            analyzer = SemanticAnalyzer()
            analyzer.analyze(ast)
            
            # 4. Interpreter
            interpreter = Interpreter()
            output = interpreter.execute(ast)
            
            # Success!
            return jsonify({
                "status": "success",
                "output": output
            })
        
        except LexerError as e:
            # Lexer error
            explanation = error_explainer.explain_error(
                "lexer", str(e), e.line, code
            )
            return jsonify({
                "status": "error",
                "line": e.line,
                "message": explanation["message"],
                "fix": explanation["fix"]
            }), 400
        
        except ParseError as e:
            # Parser error
            explanation = error_explainer.explain_error(
                "parser", str(e), e.line, code
            )
            return jsonify({
                "status": "error",
                "line": e.line,
                "message": explanation["message"],
                "fix": explanation["fix"]
            }), 400
        
        except SemanticError as e:
            # Semantic error
            explanation = error_explainer.explain_error(
                "semantic", str(e), e.line, code
            )
            return jsonify({
                "status": "error",
                "line": e.line,
                "message": explanation["message"],
                "fix": explanation["fix"]
            }), 400
        
        except RuntimeError as e:
            # Runtime error
            explanation = error_explainer.explain_error(
                "runtime", str(e), e.line, code
            )
            return jsonify({
                "status": "error",
                "line": e.line,
                "message": explanation["message"],
                "fix": explanation["fix"]
            }), 400
        
        except Exception as e:
            # Unexpected error
            return jsonify({
                "status": "error",
                "line": 0,
                "message": f"Unexpected error: {str(e)}",
                "fix": "Please check your code syntax and try again."
            }), 500
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "line": 0,
            "message": f"Server error: {str(e)}",
            "fix": "Please try again later."
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})


if __name__ == '__main__':
    print("Starting Mini C++ Compiler API Server...")
    print("Server running on http://localhost:5000")
    print("API endpoint: POST /compile")
    app.run(debug=True, host='0.0.0.0', port=5000)

