import os
from functions.config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    wd_abs = os.path.abspath(working_directory)
    if os.path.commonpath([wd_abs, full_path]) != wd_abs:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(full_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:
        with open(full_path, "r") as f:
            contents = f.read(MAX_CHARS)
            if os.path.getsize(full_path) > MAX_CHARS:
                contents += f'[...File "{file_path}" truncated at 10000 characters]' 
            return contents
    except Exception as e:
        return f'Error reading file "(file_path)": {e}'
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Reads and returns the first {MAX_CHARS} characters of the content from a specified file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to read files from, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)