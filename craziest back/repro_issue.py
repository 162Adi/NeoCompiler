
import sys
sys.path.append('c:/Neo/craziest back')
from compiler.parser import Parser
from compiler.lexer import Lexer

def repro():
    code = "int main() { arr[i] = i 2; }"
    print(f"Code: {code}")
    
    try:
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        

        try:
           parser.parse() 
        except Exception as e:
           print(f"Raw Error: {e}")
           from ai_explainer.model import AIErrorExplainer
           explainer = AIErrorExplainer()
           # Pass the raw message str(e) which contains "Expected... Found..."
           explanation = explainer.explain_error("parser", str(e), 1, code)
           print("\n--- AI Explanation ---")
           print(f"Message: {explanation['message']}")
           print(f"Fix: {explanation['fix']}")
           
    except Exception as e:
        print(f"Setup Error: {e}")

if __name__ == "__main__":
    repro()
