
import sys
import re
sys.path.append('c:/Neo/craziest back')
from ai_explainer.model import AIErrorExplainer

def test_loop_scenarios():
    explainer = AIErrorExplainer()
    
    scenarios = [
        {
            "code": "for(int i=0 i<10; i++)",
            "error_msg": "Expected ';' after for loop initialization",
            "line": 1,
            "type": "parser"
        },
        {
            "code": "for(int i=0; i<10 i++)",
            "error_msg": "Expected ';' after for loop condition",
            "line": 1,
            "type": "parser"
        },
        {
            "code": "for(i=0; i<10; i++)",
            "error_msg": "Variable 'i' not found",
            "line": 1,
            "type": "semantic"
        },
        {
            "code": "for(int i=0; i=10; i++)",
            "error_msg": "Assignment '=' found in loop condition",
            "line": 1,
            "type": "semantic"
        }
    ]
    
    print("Testing Loop Scenarios...\n")
    
    for s in scenarios:
        print(f"Code: {s['code']}")
        print(f"Error: {s['error_msg']}")
        result = explainer.explain_error(s['type'], s['error_msg'], s['line'], s['code'])
        print(f"Explanation: {result['message']}")
        print(f"Fix: {result['fix']}")
        print("-" * 50)

if __name__ == "__main__":
    test_loop_scenarios()
