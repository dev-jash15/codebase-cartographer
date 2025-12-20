import os
import json
import re
import time  # 👈 Added for sleep
import google.generativeai as genai
from dotenv import load_dotenv

# --- AI CONFIGURATION ---
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    # Using flash because it's faster, but we must respect rate limits
    model = genai.GenerativeModel('gemini-2.5-flash') 
else:
    model = None

def summarize_code_with_retry(code, name):
    """
    Sends code to Gemini with a robust retry mechanism for Rate Limits (429).
    """
    if not model: return "AI not configured", "Check .env file"
    
    max_retries = 3
    base_delay = 5 # seconds
    
    for attempt in range(max_retries):
        try:
            # Truncate code to prevent huge payloads
            prompt = f"""
            Analyze this function '{name}'.
            1. Write a 10-word summary.
            2. Write a 1-sentence WARNING about what breaks if this fails.
            Format: SUMMARY | WARNING
            Code:
            {code[:1500]}
            """
            
            response = model.generate_content(prompt)
            text = response.text.strip().replace("**", "")
            
            if "|" in text:
                return text.split("|", 1)
            return text, "Check manually"
            
        except Exception as e:
            error_msg = str(e)
            
            # Check for Rate Limit Error (429)
            if "429" in error_msg:
                wait_time = 30 # Default wait time for 429
                print(f"   ⏳ Rate limit hit for {name}. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
                continue # Try again!
            else:
                # Actual error (not rate limit)
                print(f"   ❌ Error analyzing {name}: {e}")
                return "AI Error", "Could not analyze"
                
    return "AI Timeout", "Rate limit exceeded multiple times"

# --- PARSERS (Same as before) ---

def parse_python_file(content):
    lines = content.split('\n')
    functions = []
    current_func = None
    func_indent = -1
    captured_lines = []
    def_pattern = re.compile(r'^\s*def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(')

    for line in lines:
        match = def_pattern.match(line)
        if match:
            if current_func:
                functions.append({"name": current_func, "code": "\n".join(captured_lines)})
            current_func = match.group(1)
            captured_lines = [line]
            func_indent = len(line) - len(line.lstrip())
            continue

        if current_func:
            stripped = line.strip()
            if not stripped:
                captured_lines.append(line)
                continue
            current_indent = len(line) - len(line.lstrip())
            if current_indent <= func_indent:
                functions.append({"name": current_func, "code": "\n".join(captured_lines)})
                current_func = None
                captured_lines = []
            else:
                captured_lines.append(line)

    if current_func:
        functions.append({"name": current_func, "code": "\n".join(captured_lines)})
    return functions

def parse_c_style_file(content):
    functions = []
    lines = content.split('\n')
    
    patterns = [
        re.compile(r'function\s+([a-zA-Z0-9_]+)\s*\('),
        re.compile(r'(const|let|var)\s+([a-zA-Z0-9_]+)\s*=\s*(\(.*\)|[^=]*)\s*=>'),
        re.compile(r'(public|private|protected|static|\s)\s+[\w<>[\]]+\s+([a-zA-Z0-9_]+)\s*\(')
    ]
    
    for i, line in enumerate(lines):
        for pat in patterns:
            match = pat.search(line)
            if match:
                groups = match.groups()
                name = groups[1] if len(groups) > 1 and groups[1] else groups[0]
                
                open_brackets = 0
                code_snippet = []
                found_brace = False
                
                for j in range(i, len(lines)):
                    subline = lines[j]
                    code_snippet.append(subline)
                    if '{' in subline: found_brace = True
                    open_brackets += subline.count('{')
                    open_brackets -= subline.count('}')
                    if found_brace and open_brackets == 0: break
                    if len(code_snippet) > 300: break
                
                if found_brace:
                    functions.append({"name": name, "code": "\n".join(code_snippet)})
                break 
    return functions

# --- MAIN SCANNER ---

def scan_project(root_folder):
    all_nodes = []
    IGNORE_DIRS = ['node_modules', 'venv', 'dist', '.git', '__pycache__', 'build', 'target']
    
    print(f"📂 Scanning folder: {root_folder}")
    
    for root, dirs, files in os.walk(root_folder):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for file in files:
            full_path = os.path.join(root, file)
            funcs = []
            
            try:
                if file.endswith(".py"):
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        funcs = parse_python_file(f.read())
                elif file.endswith((".js", ".jsx", ".ts", ".tsx", ".java")):
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        funcs = parse_c_style_file(f.read())

                for f in funcs:
                    print(f"   🤖 Analyzing {file}::{f['name']}...")
                    
                    # 🟢 Use the new Retry Function
                    summary, warning = summarize_code_with_retry(f['code'], f['name'])

                    node_id = f"{file}::{f['name']}"
                    all_nodes.append({
                        "id": node_id,
                        "type": "custom",
                        "data": {
                            "label": f['name'],
                            "summary": summary.strip(),
                            "warning": warning.strip(),
                            "code": f['code']
                        },
                        "position": { "x": 0, "y": 0 }
                    })
                    
                    # 🟢 IMPORTANT: Slow down intentionally to stay under rate limits
                    # 4 seconds = 15 requests per minute (safe for free tier)
                    time.sleep(4) 
                    
            except Exception as e:
                print(f"⚠️ Error parsing {file}: {e}")

    print(f"✅ Found {len(all_nodes)} functions.")
    return { "nodes": all_nodes, "edges": [] }

if __name__ == "__main__":
    scan_project(".")