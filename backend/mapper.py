import ast
import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Load API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ Error: GEMINI_API_KEY not found in .env file")
    exit(1)

# 2. Configure Gemini
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

TARGET_FILE = "demo_target.py" 

# --- NEW AI SUMMARIZATION FUNCTION (GEMINI VERSION) ---
def summarize_code_with_ai(code_snippet, function_name):
    """Calls Gemini to provide a one-sentence summary and a warning."""
    
    prompt = f"""
    Analyze the following function from a codebase.
    1. Provide a single, concise, professional summary (max 10 words) of what the function, '{function_name}', does.
    2. Provide a single, concise warning (max 15 words) about the critical module or component that relies on this function or what the function modifies.

    Code:
    ---
    {code_snippet}
    ---

    Format your response STRICTLY as a single line:
    SUMMARY | WARNING
    """
    
    try:
        # Gemini call
        response = model.generate_content(prompt)
        
        # Parse output
        raw_output = response.text.strip()
        
        # Clean up if the model adds extra formatting like **bold**
        raw_output = raw_output.replace("**", "")
        
        if "|" in raw_output:
            summary, warning = raw_output.split("|", 1)
            return summary.strip(), warning.strip()
        else:
            # Fallback if format is weird
            return raw_output, "Check code manually"
            
    except Exception as e:
        print(f"Error calling Gemini for {function_name}: {e}")
        return "AI Summary Failed", "No warning available"

# --- EXISTING CODE ANALYZER (unchanged logic) ---
class CodeAnalyzer(ast.NodeVisitor):
    def __init__(self, code_content):
        self.nodes = []
        self.edges = []
        self.current_function = None
        self.code_content = code_content

    def visit_FunctionDef(self, node):
        self.current_function = node.name
        code_snippet = ast.get_source_segment(self.code_content, node)
        
        # 🟢 CALL GEMINI HERE
        summary, warning = summarize_code_with_ai(code_snippet, node.name)

        self.nodes.append({
            "id": node.name,
            "type": "custom", 
            "data": { 
                "label": node.name,
                "summary": summary,
                "warning": warning,
                "code": code_snippet 
            },
            "position": { "x": 0, "y": 0 }
        })
        
        self.generic_visit(node)
        self.current_function = None

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and self.current_function:
            called_func = node.func.id
            self.edges.append({
                "id": f"{self.current_function}-{called_func}",
                "source": self.current_function,
                "target": called_func,
                "animated": True
            })
        self.generic_visit(node)

# --- EXECUTION BLOCK ---
if __name__ == "__main__":
    # Create dummy file if needed
    if not os.path.exists(TARGET_FILE):
        with open(TARGET_FILE, "w") as f:
            f.write("""
def process_payment(amount):
    validated = validate_user()
    if validated:
        charge_card(amount)
        send_email(amount)

def validate_user():
    # Checks database for active session
    return True 

def charge_card(amount):
    print(f"Charging ${amount}...")

def send_email(amount):
    print(f"Emailing receipt for ${amount}")
""")

    print(f"--- Analyzing {TARGET_FILE} with Gemini ---")
    with open(TARGET_FILE, "r") as source:
        code_content = source.read()
        tree = ast.parse(code_content)
        
        analyzer = CodeAnalyzer(code_content) 
        analyzer.visit(tree)
        
        output = { "nodes": analyzer.nodes, "edges": analyzer.edges }
        
        # Ensure the directory exists
        output_dir = "../frontend/src"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        output_path = os.path.join(output_dir, "graph_data.json")
        with open(output_path, "w") as json_out:
            json.dump(output, json_out, indent=2)
            print(f"✅ Gemini Analysis Complete! Data saved to {output_path}")