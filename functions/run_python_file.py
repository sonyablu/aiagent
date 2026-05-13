import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to be executed, relative to the specified directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Arguments to pass to the Python file",
            ),
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir, file_path))
        valid_target = os.path.commonpath([working_dir, target_file]) == working_dir
        if not valid_target:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file] + (args or [])
        result = subprocess.run(command, capture_output=True, text=True, cwd=working_dir, timeout=30)
        
        str = ""
        if result.returncode != 0:
            str += f'Process exited with code {result.returncode}\n'
        if result.stdout is None or result.stderr is None:
            str += 'No output produced'
        return str + f'STDOUT: {result.stdout}\nSTDERR: {result.stderr}'
    
    except Exception as e:
        return f'Error: executing Python file: {str(e)}'