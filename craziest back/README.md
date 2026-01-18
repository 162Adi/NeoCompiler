# Mini C++ Compiler with AI Error Assistant 🧠💻

A robust, full-stack Mini C++ compiler built from scratch. It features a custom-built compiler pipeline (Lexer, Parser, AST, Interpreter) and a sophisticated **Hybrid AI Error Explainer** that provides beginner-friendly debugging feedback.

## 🚀 Key Features

### 1. Custom C++ Compiler core
Built entirely in Python, this compiler supports:
- **Variables & Types**: `int`, `float`, `char`, `bool`.
- **Control Flow**: `if/else`, `for` loops, `while` loops.
- **Data Structures**: **Arrays** (declaration, access, assignment `arr[i] = x`, logic).
- **IO**: `cout` for output.
- **Blocks & Scope**: Nested scopes and variable shadowing.

### 2. Smart AI Error Explainer 🤖 (Local AI Only)
The error handling system uses a **Local LLM First** approach, specifically using **GPT-2** (default) or **Phi-2**.

**How IT WORKS (The "Under the Hood" Details):**

1.  **Error Interception 🛑**:
    *   When the compiler fails (Lexer, Parser, or Semantic Analyzer), the Python backend captures the raw error message (e.g., `ParseError: Expected ';'`).
    *   It grabs the **Code Snippet** around the error line (usually +/- 2 lines).

2.  **Logic Dispatch 🔀**:
    *   First, it checks a **Regex Expert System** in `model.py`. This system has 50+ hand-written patterns for common C++ errors (like missing operators or extra semicolons).
    *   If a regex matches, it returns a 100% accurate, hardcoded fix instantly.

3.  **Local LLM Inference 🧠**:
    *   If no regex matches, the system constructs a **Prompt** for the local LLM.
    *   **Prompt Structure**:
        ```text
        You are a helpful C++ programming assistant.
        Code snippet:
        [... user code ...]

        Error detected at line 5: expected ';'
        Explain the error and provide a fix in a JSON-like format.
        ```
    *   **Generation**: The system uses `transformers` pipeline to generate text. It uses a temperature of 0.7 for creativity and max tokens limit to keep specific.

4.  **Output Parsing 🧩**:
    *   The LLM generates a paragraph. The backend strips the prompt and looks for keywords like "Message:" and "Fix:".
    *   It formats this into a clean JSON response `{ "message": "...", "fix": "..." }` sent back to the frontend.

**Why Local GPT-2?**
We default to GPT-2 because it is lightweight (~500MB) and runs locally on CPU without needing an internet connection. You can switch to **Microsoft Phi-2** in `model.py` for smarter results if you have more RAM.

### 3. "No-Nonsense" Error Messages
We spent significant effort eliminating misleading error messages:
- **"Missing Semicolon"**: Only reported when actually missing. Won't trigger if you forget an operator or have an extra semicolon.
- **For Loop Intelligence**: Understands `init`, `condition`, and `update` separately. Won't ask you to put a semicolon after `{`.
- **Operator Logic**: Correctly identifies `arr[i] = i 2` as a "Missing Operator" error, not a syntax error.

---

## 🏗️ Architecture

### Frontend (`craziest front`)
- **Tech**: Vanilla HTML/CSS/JS.
- **Editor**: Monaco Editor (VS Code core) for a rich coding experience.
- **Communication**: Sends code to backend via HTTP POST.

### Backend (`craziest back`)
- **Tech**: Python, Flask.
- **Compiler Components**:
    - `lexer.py`: Tokenizes source code.
    - `parser.py`: Builds Abstract Syntax Tree (AST).
    - `semantic_analyzer.py`: Type checking and logic validation.
    - `interpreter.py`: Executes the AST.
- **AI Module** (`ai_explainer/`):
    - `model.py`: Orchestrates the AI logic (Rule -> GPT-4 -> GPT-2).

---

## 🛠️ Setup & Running

### Prerequisites
- Python 3.8+
- Node.js (for frontend package management)

### 1. Install Backend Dependencies
```bash
cd "craziest back"
pip install -r requirements.txt
pip install openai python-dotenv transformers torch  # For AI features
# Note: Ensure you have standard flask dependencies too
```

### 2. Configure Environment (Optional for GPT-4)
Create a `.env` file in `craziest back/`:
```ini
OPENAI_API_KEY=your-key-here
```

### 3. Run the Project
We have unified the startup commands. You can start both frontend and backend easily.

**Start Backend (API Server):**
```bash
cd "craziest back"
npm start
# OR: python api/server.py
```

**Start Frontend:**
```bash
cd "craziest front"
npm start
# OR: python -m http.server 8000
```

Access the compiler at `http://localhost:8000`!

---

## 📂 Project Structure

```
c:/Neo/
├── craziest front/       # Frontend UI
│   ├── app.js           # Logic & API calls
│   ├── index.html       # Main UI
│   └── package.json     # Frontend scripts
│
├── craziest back/        # Compiler Backend
│   ├── api/             # Flask Server
│   ├── compiler/        # Core Compiler Logic
│   │   ├── lexer.py
│   │   ├── parser.py
│   │   └── interpreter.py
│   ├── ai_explainer/    # AI Logic
│   │   ├── model.py     # Hybrid Explainer Class
│   │   └── fine_tune.py # Training script
│   └── package.json     # Backend scripts
└── README.md            # This file
```
