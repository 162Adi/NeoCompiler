"""
AI Error Explainer Model.
Uses a fine-tuned transformer model to explain errors in plain English.
"""


import json
import os
from typing import Dict, Optional, Tuple
import re
import logging

# Try to import transformers for local LLM support
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
    import torch
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

# Import OpenAI support
try:
    from openai import OpenAI
    from dotenv import load_dotenv
    load_dotenv()
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

class LLMExplainer:
    """Uses a local LLM (GPT-2) to explain errors."""
    
    def __init__(self, model_name="gpt2"):
        self.model_name = model_name
        self.pipeline = None
        self.tokenizer = None
        self.max_tokens = 150
        
    def _load_model(self):
        """Lazy load the model to speed up server startup."""
        if not HAS_TRANSFORMERS:
            return False
            
        if self.pipeline is None:
            try:
                # Check for fine-tuned model first
                model_to_use = "trained_model" if os.path.exists("trained_model") else self.model_name
                print(f"Loading LLM model: {model_to_use}...")
                
                self.tokenizer = AutoTokenizer.from_pretrained(model_to_use)
                model = AutoModelForCausalLM.from_pretrained(model_to_use)
                
                self.pipeline = pipeline(
                    "text-generation",
                    model=model,
                    tokenizer=self.tokenizer,
                    max_new_tokens=100,
                    truncation=True
                )
                print("LLM model loaded successfully.")
                return True
            except Exception as e:
                print(f"Failed to load LLM: {e}")
                return False
        return True

    def explain(self, code_snippet: str, error_message: str, line: int) -> Optional[Dict[str, str]]:
        """Generate explanation using LLM."""
        if not self._load_model():
            return None
            
        # Construct a prompt that encourages helpful explanations
        is_loop = "for" in code_snippet or "while" in code_snippet
        role = "C++ loop logic expert" if is_loop else "helpful C++ programming assistant"
        
        prompt = (f"You are a {role}.\n"
                  f"Code snippet:\n{code_snippet}\n\n"
                  f"Error detected at line {line}: {error_message}\n\n"
                  f"Analyze the loop structure (initialization, condition, update) and syntax carefully.\n" if is_loop else ""
                  f"Explain the error and provide a fix in a JSON-like format with 'message' and 'fix'.\n"
                  f"Explanation:")
        
        try:
            # Generate response
            response = self.pipeline(prompt, num_return_sequences=1)[0]['generated_text']
            
            # Extract the new text generated
            generated_text = response[len(prompt):].strip()
            
            # Simple heuristic cleaning if the model rambles
            if "Fix:" in generated_text:
                parts = generated_text.split("Fix:")
                message = parts[0].replace("Message:", "").strip()
                fix = parts[1].strip()
            else:
                message = generated_text.split("\n")[0]
                fix = "Check the code based on the explanation."

            return {
                "message": f"AI Suggestion: {message[:250]}",
                "fix": fix[:150]
            }
        except Exception as e:
            print(f"LLM inference failed: {e}")
            return None



class GPT4Explainer:
    """Uses OpenAI GPT-4 to explain errors."""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = None
        if self.api_key and HAS_OPENAI:
            self.client = OpenAI(api_key=self.api_key)
            
    def is_available(self):
        return self.client is not None

    def explain(self, code_snippet: str, error_message: str, line: int) -> Optional[Dict[str, str]]:
        """Generate explanation using GPT-4."""
        if not self.is_available():
            return None
            
        system_prompt = "You are an expert C++ programming mentor. Your goal is to provide precise, helpful, and beginner-friendly error explanations."
        user_prompt = (f"Code snippet:\n{code_snippet}\n\n"
                       f"Error detected at line {line}: {error_message}\n\n"
                       f"Analyze the code and error. Provide a JSON response with two keys:\n"
                       f"1. 'message': A clear explanation of what is wrong.\n"
                       f"2. 'fix': A specific instruction on how to fix it.\n"
                       f"Response format: {{ 'message': '...', 'fix': '...' }}")
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={ "type": "json_object" }
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"GPT-4 inference failed: {e}")
            return None

class AIErrorExplainer:
    """
    AI-powered error explainer.
    Uses pattern matching and rule-based system with accurate error detection.
    """
    
    def __init__(self, training_data_path: Optional[str] = None):
        """Initialize the error explainer."""
        self.gpt4 = GPT4Explainer()
        self.llm = LLMExplainer()
        if training_data_path and os.path.exists(training_data_path):
            self.training_data = self._load_training_data(training_data_path)
        else:
            self.training_data = []
    
    def _load_training_data(self, path: str) -> list:
        """Load training data from file."""
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load training data: {e}")
            return []
    
    def explain_error(self, error_type: str, error_message: str, 
                     line: int, code_snippet: str = "") -> Dict[str, str]:
        """
        Explain an error in plain English with accurate, specific messages.
        
        Args:
            error_type: 'syntax' or 'semantic'
            error_message: Raw error message from compiler
            line: Line number where error occurred
            code_snippet: Code around the error (optional)
        
        Returns:
            Dictionary with 'message' and 'fix' keys
        """
        # Extract the actual error from the message
        message_lower = error_message.lower()
        
        # Check for invalid characters FIRST (most specific)
        invalid_char_match = re.search(r"invalid character ['\"]([^'\"]+)['\"]", message_lower)
        if invalid_char_match:
            char = invalid_char_match.group(1)
            return {
                "message": f"Invalid character '{char}' found. This character is not supported in C++ code.",
                "fix": f"Remove '{char}' from line {line}. If you need a special character, use valid C++ operators instead."
            }
        
        unexpected_char_match = re.search(r"unexpected character ['\"]([^'\"]+)['\"]", message_lower)
        if unexpected_char_match:
            char = unexpected_char_match.group(1)
            ascii_match = re.search(r"ascii (\d+)", message_lower)
            ascii_code = ascii_match.group(1) if ascii_match else None
            
            # Provide specific guidance for common invalid characters
            char_guidance = {
                '#': "The '#' character is used for preprocessor directives (like #include), which are not supported in this compiler.",
                '$': "The '$' character is not valid in C++ code. Did you mean to use a variable name?",
                '@': "The '@' character is not valid in C++ code.",
                '`': "The '`' character (backtick) is not valid in C++ code. Did you mean a single quote ' or double quote \"?",
                '?': "The '?' character is used for ternary operator (?:), which is not yet supported.",
                '\\': "The '\\' character is used for escape sequences in strings, which are not fully supported.",
            }
            
            guidance = char_guidance.get(char, f"This character (ASCII {ascii_code}) is not valid in C++ code.")
            
            return {
                "message": f"Unexpected character '{char}' found on line {line}. {guidance}",
                "fix": f"Remove '{char}' from line {line} or replace it with a valid C++ operator or symbol."
            }
        
        # Lexer errors - specific character issues
        if "lexererror" in message_lower or error_type == "lexer":
            if "unexpected" in message_lower or "invalid" in message_lower:
                # Already handled above
                pass
            else:
                return {
                    "message": f"Syntax error detected: {error_message}",
                    "fix": f"Check line {line} for invalid syntax or characters."
                }
        
        # Parser errors - structure issues
        if "parseerror" in message_lower or error_type == "parser":
            # Loop-specific semicolon errors
            if "expected ';'" in message_lower and "for loop" in message_lower:
                if "initialization" in message_lower:
                     # Check if we found a value instead of a semicolon
                     found_match = re.search(r"found ['\"]([^'\"]+)['\"]", message_lower)
                     found_val = found_match.group(1) if found_match else ""
                     
                     if found_val and (found_val.isdigit() or found_val.isidentifier()):
                         return {
                             "message": f"Invalid syntax in 'for' loop initialization on line {line}. You have '{found_val}' where a semicolon was expected.",
                             "fix": f"You are likely missing an assignment operator '=' or a semicolon. Example: 'i = {found_val};' or 'int i = {found_val};'"
                         }
                         
                     return {
                        "message": f"Missing semicolon in 'for' loop initialization on line {line}.",
                        "fix": "Add ';' after the initialization part. Format: for(init; condition; update)"
                    }
                if "condition" in message_lower:
                     # Check if we found a value instead of a semicolon
                     found_match = re.search(r"found ['\"]([^'\"]+)['\"]", message_lower)
                     found_val = found_match.group(1) if found_match else ""
                     
                     if found_val and (found_val.isdigit() or found_val.isidentifier()):
                         return {
                             "message": f"Invalid syntax in 'for' loop condition on line {line}. You have '{found_val}' where a semicolon was expected.",
                             "fix": f"You are likely missing a comparison operator like '<' or '>' before '{found_val}'. Example: 'i < {found_val}'."
                         }
                         
                     return {
                        "message": f"Missing semicolon in 'for' loop condition on line {line}.",
                        "fix": "Add ';' after the condition. Format: for(init; condition; update)"
                    }

            # Missing operator in statement (e.g. x = 5 6;)
            if "expected ';'" in message_lower and "found" in message_lower:
                found_match = re.search(r"found ['\"]([^'\"]+)['\"]", message_lower)
                found_val = found_match.group(1) if found_match else "value"
                
                # If we found a number or variable where we expected ';', it's likely a missing operator
                if found_val.isdigit() or found_val.isidentifier() or found_val in ['true', 'false']:
                    return {
                        "message": f"Missing operator on line {line}. You have two values (`{found_val}`) side-by-side without an operator.",
                        "fix": f"Add an operator like '+', '-', '*', '/', '%', '==', or '&&' before '{found_val}'. Check for missing operators."
                    }

            # Missing semicolon (Generic)
            # Missing semicolon
            # Ensure we don't catch "Unexpected token: SEMICOLON" or "Extra semicolon" as a missing semicolon error
            if "expected ';'" in message_lower or ("semicolon" in message_lower and "unexpected" not in message_lower and "extra" not in message_lower):
                # Find the line context
                lines = code_snippet.split('\n') if code_snippet else []
                if line > 0 and line <= len(lines):
                    problem_line = lines[line - 1].strip()
                    return {
                        "message": f"Missing semicolon on line {line}. Every statement in C++ must end with a semicolon.",
                        "fix": f"Add ';' at the end of line {line}. Example: '{problem_line};'"
                    }
                return {
                    "message": f"Missing semicolon on line {line}. Every statement in C++ must end with a semicolon.",
                    "fix": f"Add ';' at the end of the statement on line {line}."
                }
            
            # Missing brace
            if "expected '{'" in message_lower:
                if "array initialization" in message_lower:
                    return {
                        "message": f"Invalid array initialization on line {line}. Arrays must be initialized with a list of values inside braces.",
                        "fix": f"Use braces for array values. Example: 'int arr[3] = {{1, 2, 3}};'."
                    }
                return {
                    "message": f"Missing opening brace '{{' on line {line}. Loops and code blocks need opening braces.",
                    "fix": f"Add '{{' after the loop condition or statement on line {line}."
                }
            
            if "expected '}}'" in message_lower or "expected '}'" in message_lower:
                return {
                    "message": f"Missing closing brace '}}' on line {line}. Every opening brace '{{' needs a matching closing brace '}}'.",
                    "fix": f"Add '}}' to close the code block. Check that all braces are properly matched."
                }
            
            # Missing parenthesis
            if "expected '('" in message_lower:
                # Determine context (if, for, while)
                context_msg = "Conditions"
                fix_msg = "keyword"
                
                lines = code_snippet.split('\n') if code_snippet else []
                if line > 0 and line <= len(lines):
                    line_content = lines[line-1]
                    if "if" in line_content:
                        context_msg = "'if' statement conditions"
                        fix_msg = "'if' keyword"
                    elif "for" in line_content or "while" in line_content:
                        context_msg = "Loop conditions"
                        fix_msg = "'for' or 'while' keyword"
                
                return {
                    "message": f"Missing opening parenthesis '(' on line {line}. {context_msg} need parentheses.",
                    "fix": f"Add '(' after the {fix_msg} on line {line}."
                }
            
            if "expected ')'" in message_lower:
                return {
                    "message": f"Missing closing parenthesis ')' on line {line}. Every opening '(' needs a matching ')'.",
                    "fix": f"Add ')' to close the condition. Check that all parentheses are properly matched."
                }
            
            # Extra semicolon
            if "extra semicolon" in message_lower:
                return {
                    "message": f"Extra semicolon found on line {line}. You likely typed ';;' by mistake or have a semicolon where it doesn't belong.",
                    "fix": f"Remove the extra semicolon on line {line}."
                }
            
            # Incomplete condition / syntax
            if "unexpected token" in message_lower:
                token_match = re.search(r"token in expression: ([^ ]+)", message_lower) or \
                              re.search(r"token: ([^ ]+)", message_lower)
                token = token_match.group(1) if token_match else "found"
                
                # Check for incomplete valid operators
                if token == ';' or token == ')':
                    return {
                        "message": f"Incomplete expression or condition on line {line}. It looks like you stopped typing halfway.",
                        "fix": f"Complete the expression before the '{token}'. Example: 'i < 10' instead of 'i <'."
                    }
            
            # Generic parser error
            return {
                "message": f"Syntax error on line {line}: {error_message}",
                "fix": f"Check the syntax on line {line}. Make sure all brackets, braces, and parentheses are properly matched."
            }
        
        # Semantic errors - logic issues
        if "semanticerror" in message_lower or error_type == "semantic":
            # Variable used before declaration
            if "used before declaration" in message_lower or "not found" in message_lower:
                var_match = re.search(r"variable ['\"](\w+)['\"]", message_lower, re.IGNORECASE)
                var_name = var_match.group(1) if var_match else "variable"
                return {
                    "message": f"Variable '{var_name}' is used on line {line} but was never declared. You must declare variables before using them.",
                    "fix": f"Add 'int {var_name};' before line {line}, or check if you meant to use a different variable name."
                }
            
            # Missing assignment operator
            if "missing assignment operator" in message_lower or "missing assignment" in message_lower:
                return {
                     "message": f"Missing assignment operator '=' on line {line}. You have a variable followed by a value but no '='.",
                     "fix": f"Add '=' between the variable and the value. Example: 'int x = 5;' instead of 'int x 5;'"
                }
            
            # Missing operator in condition (e.g. if(i 2 == 0))
            if "expected ')'" in message_lower and "found" in message_lower:
                found_match = re.search(r"found ['\"]([^'\"]+)['\"]", message_lower)
                found_val = found_match.group(1) if found_match else "value"
                
                # If we found a number or variable where we expected ')', it's likely a missing operator
                if found_val.isdigit() or found_val.isidentifier() or found_val in ['true', 'false']:
                    return {
                        "message": f"Missing operator in condition on line {line}. You have two values (`{found_val}`) side-by-side without an operator.",
                        "fix": f"Add an operator like '+', '-', '*', '/', '%', '==', or '&&' before '{found_val}'."
                    }

            # Assignment in condition
            if "assignment" in message_lower and "condition" in message_lower:
                return {
                    "message": f"Assignment operator '=' found in loop condition on line {line}. This assigns a value instead of comparing.",
                    "fix": f"Change '=' to '==' (double equals) on line {line} to compare values instead of assigning."
                }
            
            # Infinite loop
            if "infinite loop" in message_lower or "exceeded maximum iterations" in message_lower:
                return {
                    "message": f"Infinite loop detected on line {line}. The loop condition never becomes false, so it runs forever.",
                    "fix": "Make sure the loop variable changes inside the loop body (e.g., add 'i++;' or 'i = i + 1;')."
                }
            
            # Division/modulo by zero
            if "division by zero" in message_lower or "modulo by zero" in message_lower:
                return {
                    "message": f"Division or modulo by zero on line {line}. You cannot divide by zero.",
                    "fix": "Check your division or modulo operation and make sure the denominator is not zero."
                }
            
            # Generic semantic error
            return {
                "message": f"Semantic error on line {line}: {error_message}",
                "fix": f"Check the logic on line {line}. Make sure all variables are declared and initialized before use."
            }
        
        # Runtime errors
        if "runtimeerror" in message_lower or error_type == "runtime":
            if "division by zero" in message_lower or "modulo by zero" in message_lower:
                return {
                    "message": f"Runtime error: Division or modulo by zero on line {line}.",
                    "fix": "Check your division or modulo operation. The denominator must not be zero."
                }
            
            if "not found" in message_lower:
                var_match = re.search(r"['\"](\w+)['\"]", message_lower)
                var_name = var_match.group(1) if var_match else "variable"
                return {
                    "message": f"Variable '{var_name}' not found on line {line}.",
                    "fix": f"Make sure '{var_name}' is declared before line {line}."
                }
            
            return {
                "message": f"Runtime error on line {line}: {error_message}",
                "fix": f"Check the execution logic on line {line}."
            }
        
        # Default - analyze the actual error message
        # Try to extract specific information
        if "expected" in message_lower:
            expected_match = re.search(r"expected ['\"]([^'\"]+)['\"]", message_lower)
            if expected_match:
                expected = expected_match.group(1)
                return {
                    "message": f"Syntax error on line {line}: Expected '{expected}' but found something else.",
                    "fix": f"Add '{expected}' where it's missing on line {line}."
                }
        
        
        # Priority: Fallback to GPT-4 if configured
        # (Disabled by user request, favoring local model)
        # if self.gpt4.is_available():
        #     gpt4_result = self.gpt4.explain(code_snippet, error_message, line)
        #     if gpt4_result:
        #         return gpt4_result

        # Fallback to LLM if enabled
        if HAS_TRANSFORMERS:
            llm_result = self.llm.explain(code_snippet, error_message, line)
            if llm_result:
                return llm_result
        
        # Final fallback - use the actual error message
        return {
            "message": f"Error on line {line}: {error_message}",
            "fix": f"Review the code on line {line} and check for syntax or logic errors."
        }



