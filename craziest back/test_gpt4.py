
import sys
import os
from dotenv import load_dotenv

sys.path.append('c:/Neo/craziest back')
# Load env before importing model to ensure OPENAI_API_KEY is available
load_dotenv('c:/Neo/craziest back/.env')

from ai_explainer.model import AIErrorExplainer

def test_gpt4():
    print(f"Checking API Key: {'Found' if os.getenv('OPENAI_API_KEY') else 'Not Found'}")
    
    explainer = AIErrorExplainer()
    
    if explainer.gpt4.is_available():
        print("GPT-4 Explainer is AVAILABLE.")
        
        code = "int main() { int x = 10 return x; }"
        error = "Expected ';' after variable declaration"
        line = 1
        
        print(f"\nAsking GPT-4 to explain: {error}")
        result = explainer.gpt4.explain(code, error, line)
        print("\nResult:")
        print(result)
    else:
        print("GPT-4 Explainer is NOT available (Missing API Key or dependencies).")
        print("Required: OPENAI_API_KEY in .env and 'openai' package installed.")

if __name__ == "__main__":
    test_gpt4()
