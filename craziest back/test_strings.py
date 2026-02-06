from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic_analyzer import SemanticAnalyzer
from compiler.interpreter import Interpreter

def test_string_output():
    code = """
    int main() {
        cout << "Hello World";
        cout << "The sum is: ";
        cout << 10 + 20;
    }
    """
    
    print("Testing string output...")
    try:
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        # print("Tokens:", tokens)
        
        parser = Parser(tokens)
        ast = parser.parse()
        # print("AST:", ast)
        
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
        print("Semantic Analysis passed")
        
        interpreter = Interpreter()
        output = interpreter.execute(ast)
        print("Output:", repr(output))
        
        if "Hello World" in output and ("The sum is: 30" in output or "The sum is:  30" in output):
            print("SUCCESS: String output verified!")
        else:
            print(f"FAILURE: Output mismatch. Got: {repr(output)}")
            
    except Exception as e:
        print(f"FAILED with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_string_output()
