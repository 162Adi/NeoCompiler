"""
Test script for the mini C++ compiler.
Tests various programs to ensure the compiler works correctly.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compiler import Lexer, Parser, SemanticAnalyzer, Interpreter
from compiler.lexer import LexerError
from compiler.parser import ParseError
from compiler.semantic_analyzer import SemanticError
from compiler.interpreter import RuntimeError


def test_program(code: str, expected_output: str = None, should_fail: bool = False):
    """Test a program and check if it produces expected output or fails correctly."""
    print(f"\n{'='*60}")
    print(f"Testing program:")
    print(code)
    print(f"{'='*60}")
    
    try:
        # Compiler pipeline
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
        
        interpreter = Interpreter()
        output = interpreter.execute(ast)
        
        if should_fail:
            print(f"❌ FAILED: Expected error but got success. Output: {output}")
            return False
        
        if expected_output is not None and output != expected_output:
            print(f"❌ FAILED: Expected '{expected_output}', got '{output}'")
            return False
        
        print(f"✅ SUCCESS: Output = '{output}'")
        return True
    
    except (LexerError, ParseError, SemanticError, RuntimeError) as e:
        if should_fail:
            print(f"✅ SUCCESS: Correctly caught error: {e}")
            return True
        else:
            print(f"❌ FAILED: Unexpected error: {e}")
            return False
    except Exception as e:
        print(f"❌ FAILED: Unexpected exception: {e}")
        return False


def main():
    """Run all tests."""
    print("🧪 Testing Mini C++ Compiler\n")
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Simple for loop
    tests_total += 1
    code1 = """int main() {
    for(int i = 0; i < 5; i++) {
        cout << i;
    }
}"""
    if test_program(code1, expected_output="0 1 2 3 4"):
        tests_passed += 1
    
    # Test 2: While loop
    tests_total += 1
    code2 = """int main() {
    int i = 0;
    while(i < 5) {
        cout << i;
        i++;
    }
}"""
    if test_program(code2, expected_output="0 1 2 3 4"):
        tests_passed += 1
    
    # Test 3: Nested loops
    tests_total += 1
    code3 = """int main() {
    for(int i = 0; i < 3; i++) {
        for(int j = 0; j < 2; j++) {
            cout << i;
        }
    }
}"""
    if test_program(code3, expected_output="0 0 1 1 2 2"):
        tests_passed += 1
    
    # Test 4: Arithmetic in loop
    tests_total += 1
    code4 = """int main() {
    int sum = 0;
    for(int i = 1; i <= 5; i++) {
        sum = sum + i;
    }
    cout << sum;
}"""
    if test_program(code4, expected_output="15"):
        tests_passed += 1
    
    # Test 5: Missing semicolon (should fail)
    tests_total += 1
    code5 = """int main() {
    int i = 0
    for(int j = 0; j < 5; j++) {
        cout << j;
    }
}"""
    if test_program(code5, should_fail=True):
        tests_passed += 1
    
    # Test 6: Undeclared variable (should fail)
    tests_total += 1
    code6 = """int main() {
    for(int i = 0; i < 5; i++) {
        cout << j;
    }
}"""
    if test_program(code6, should_fail=True):
        tests_passed += 1
    
    # Test 7: Assignment in condition (should fail)
    tests_total += 1
    code7 = """int main() {
    int i = 0;
    while(i = 5) {
        cout << i;
        i++;
    }
}"""
    if test_program(code7, should_fail=True):
        tests_passed += 1
    
    # Summary
    print(f"\n{'='*60}")
    print(f"📊 Test Results: {tests_passed}/{tests_total} passed")
    print(f"{'='*60}")
    
    if tests_passed == tests_total:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"⚠️  {tests_total - tests_passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())

