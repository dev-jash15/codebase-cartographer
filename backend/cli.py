import os
import typer
import uvicorn
import webbrowser
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from mapper import scan_project 

app = FastAPI()

# Global variable to store the path the user wants to scan
# Default to current directory "."
TARGET_DIRECTORY = "."

# 1. API Endpoint
@app.get("/api/graph")
def get_graph():
    # Use the global variable we set when the command started
    print(f"🔍 Scanning: {os.path.abspath(TARGET_DIRECTORY)}")
    return scan_project(TARGET_DIRECTORY)

# 2. Serve Static UI
dist_path = os.path.join(os.path.dirname(__file__), "dist")

if os.path.exists(dist_path):
    app.mount("/", StaticFiles(directory=dist_path, html=True), name="static")

# 3. The CLI Command
def start(path: str = typer.Argument(".", help="The folder path to analyze")):
    """
    Launch Codebase Cartographer.
    Example: python cli.py "C:/Projects/MyApp"
    """
    global TARGET_DIRECTORY
    
    # Check if path exists
    if not os.path.exists(path):
        print(f"❌ Error: Path '{path}' does not exist.")
        return

    # Set the global target
    TARGET_DIRECTORY = path
    
    print(f"🚀 Launching Codebase Cartographer for: {path}")
    print("👉 Open http://localhost:8000 in your browser")
    
    webbrowser.open("http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    typer.run(start)