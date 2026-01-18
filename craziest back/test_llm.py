
import sys
sys.path.append('c:/Neo/craziest back')
from ai_explainer.model import AIErrorExplainer

def test_llm_fallback():
    print("Initializing Explainer...")
    explainer = AIErrorExplainer()
    
    # Simulate a syntax error that regex won't catch nicely
    code = "arr[i] = i * 3 1;"
    error_msg = "Syntax error: unexpected token '1'"
    line = 10
    
    print("\nTesting Explanation...")
    # This should trigger the LLM fallback
    result = explainer.explain_error("parser", error_msg, line, code)
    
    print("\nResult:")
    print(result)

if __name__ == "__main__":
    test_llm_fallback()
