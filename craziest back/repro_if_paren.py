from ai_explainer.model import AIErrorExplainer

print("Starting test script...")

def test_if_missing_paren():
    explainer = AIErrorExplainer()
    
    code = """int main() {
    int x = 10;
    if x > 5 {
        cout << x;
    }
}"""
    # Simulate the raw error message from parser
    error_msg = "Expected '('" 
    line = 3
    
    explanation = explainer.explain_error("parser", error_msg, line, code)
    
    print("Code:")
    print(code)
    print("\nError Explanation Result:")
    print(explanation)
    
    if "'if' statement conditions" in explanation['message'] and "'if' keyword" in explanation['fix']:
        print("\nSUCCESS: Correct explanation for 'if' statement.")
    else:
        print("\nFAILURE: Explanation is still generic or wrong.")

if __name__ == "__main__":
    test_if_missing_paren()
