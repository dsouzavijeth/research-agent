import os
import re
from langchain_core.tools import tool

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"Output directory set to: {OUTPUT_DIR}")

def _safe_filename(filename: str) -> str:
    filename = filename.strip().replace(" ", "_")
    filename = re.sub(r"[^a-zA-Z0-9._-]", "", filename)
    if not filename.endswith(".md"):
        filename += ".md"
    if not filename:
        filename = "report.md"
    return filename


@tool
def write_markdown_file(filename: str, content: str) -> str:
    """Write markdown content to a file in the output directory."""
    safe_name = _safe_filename(filename)
    path = os.path.join(OUTPUT_DIR, safe_name)

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    return f"Saved markdown report to: {path}"


@tool
def list_output_files() -> str:
    """List files currently present in the output directory."""
    files = os.listdir(OUTPUT_DIR)
    if not files:
        return "The output directory is empty."
    return "\n".join(files)


async def get_writer_tools():
    return [write_markdown_file, list_output_files], None
