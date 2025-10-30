import os, subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    wd_abs = os.path.abspath(working_directory)
    if os.path.commonpath([wd_abs, full_path]) != wd_abs:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found.'
    
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    
    try:
        result = subprocess.run(
            ["python", str(full_path), *args], 
            cwd=str(working_directory),
            capture_output=True, 
            text=True,
            timeout=30
            )
        
        answer = []
        if result.stdout:
            answer.append(f"STDOUT: {result.stdout}")
        if result.stderr:
            answer.append(f"STDERR: {result.stderr}")
        if result.returncode != 0:
            answer.append(f"Process exited with code {result.returncode}")
        if not answer:
            return "No output produced"
        return "\n".join(answer)
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the working directory and returns the output from the interpreter.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file_path of the file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to pass to the Python file.",
                ),
                description="Optional arguments to pass to the Python file.",
            ),
        },
        required=["file_path"],
    ),
)