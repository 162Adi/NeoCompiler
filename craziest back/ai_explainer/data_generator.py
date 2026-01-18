"""
Training data generator for AI error explainer.
Generates examples of correct and incorrect C++ loop programs.
"""

import json
import random
from typing import List, Dict


class TrainingDataGenerator:
    """Generates training data for the AI error explainer."""
    
    def __init__(self):
        self.examples = []
    
    def generate_training_data(self, num_examples: int = 500) -> List[Dict]:
        """Generate training examples."""
        examples = []
        
        # Common error patterns
        error_types = [
            "missing_semicolon",
            "missing_brace",
            "assignment_in_condition",
            "undeclared_variable",
            "uninitialized_variable",
            "infinite_loop",
            "wrong_cout_syntax",
            "missing_parentheses",
        ]
        
        for _ in range(num_examples):
            error_type = random.choice(error_types)
            example = self.generate_error_example(error_type)
            examples.append(example)
        
        return examples
    
    def generate_error_example(self, error_type: str) -> Dict:
        """Generate a specific error example."""
        if error_type == "missing_semicolon":
            return {
                "code": "int main() {\nint i = 0\nfor(int j = 0; j < 5; j++) {\ncout << j;\n}\n}",
                "error_type": "syntax",
                "line": 2,
                "error_message": "You forgot a semicolon after variable declaration.",
                "fix": "Add ';' at the end of line 2: 'int i = 0;'"
            }
        
        elif error_type == "missing_brace":
            return {
                "code": "int main() {\nfor(int i = 0; i < 5; i++)\ncout << i;\n}",
                "error_type": "syntax",
                "line": 2,
                "error_message": "Missing opening brace '{' after for loop condition.",
                "fix": "Add '{' after 'i++)' on line 2"
            }
        
        elif error_type == "assignment_in_condition":
            return {
                "code": "int main() {\nint i = 0;\nwhile(i = 5) {\ncout << i;\ni++;\n}\n}",
                "error_type": "semantic",
                "line": 3,
                "error_message": "Assignment '=' found in loop condition. Did you mean to use '==' for comparison?",
                "fix": "Change 'i = 5' to 'i == 5' on line 3"
            }
        
        elif error_type == "undeclared_variable":
            return {
                "code": "int main() {\nfor(int i = 0; i < 5; i++) {\ncout << j;\n}\n}",
                "error_type": "semantic",
                "line": 3,
                "error_message": "Variable 'j' is used before declaration. Did you forget to declare it with 'int j;'?",
                "fix": "Declare variable 'j' before using it, or use 'i' instead if that's what you meant"
            }
        
        elif error_type == "uninitialized_variable":
            return {
                "code": "int main() {\nint i;\nfor(int j = 0; j < i; j++) {\ncout << j;\n}\n}",
                "error_type": "semantic",
                "line": 3,
                "error_message": "Variable 'i' is used before initialization.",
                "fix": "Initialize 'i' before using it in the loop: 'int i = 10;'"
            }
        
        elif error_type == "infinite_loop":
            return {
                "code": "int main() {\nint i = 0;\nwhile(i < 10) {\ncout << i;\n}\n}",
                "error_type": "semantic",
                "line": 3,
                "error_message": "This loop will run forever because 'i' never changes inside the loop.",
                "fix": "Add 'i++;' inside the loop body to increment 'i'"
            }
        
        elif error_type == "wrong_cout_syntax":
            return {
                "code": "int main() {\nfor(int i = 0; i < 5; i++) {\ncout > i;\n}\n}",
                "error_type": "syntax",
                "line": 3,
                "error_message": "Wrong operator used with cout. Use '<<' instead of '>'.",
                "fix": "Change 'cout > i;' to 'cout << i;' on line 3"
            }
        
        elif error_type == "missing_parentheses":
            return {
                "code": "int main() {\nfor(int i = 0; i < 5; i++ {\ncout << i;\n}\n}",
                "error_type": "syntax",
                "line": 2,
                "error_message": "Missing closing parenthesis ')' in for loop.",
                "fix": "Add ')' before '{' on line 2: 'for(int i = 0; i < 5; i++) {'"
            }
        
        # Default case
        return {
            "code": "int main() {\nint i = 0;\n}",
            "error_type": "syntax",
            "line": 1,
            "error_message": "Unknown error",
            "fix": "Check your code syntax"
        }
    
    def save_training_data(self, filename: str = "training_data/examples.json"):
        """Save training data to file."""
        examples = self.generate_training_data()
        with open(filename, 'w') as f:
            json.dump(examples, f, indent=2)
        return examples


if __name__ == "__main__":
    generator = TrainingDataGenerator()
    examples = generator.save_training_data()
    print(f"Generated {len(examples)} training examples")

