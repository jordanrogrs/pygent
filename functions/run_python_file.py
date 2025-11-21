import os, subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    target_file = os.path.abspath(os.path.join(working_directory, file_path))
    if not target_file.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(target_file):
        return f'Error: File "{file_path}" not found.'
    if not target_file.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    try:
        args = ["python", target_file] + args
        print("DEBUG run_python_file:", abs_working_dir, target_file)
        process = subprocess.run(args, timeout=30, capture_output=True, check=True, cwd=abs_working_dir)
        result = f'STDOUT: {process.stdout}\nSTDERR: {process.stderr}'
        if process.returncode != 0:
            return result + f"Process exited with code {process.returncode}"
        if not process.stdout and not process.stderr:
            return "No output produced."
        return result
    except Exception as e:
        return f'Error: executing Python file: {e}'

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file within the working directory and returns the output from the interpreter.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to a python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to pass to the Python file.",
                ),
                description="A list of optional arguments to execute with the python file.",
            ),
        },
        required=["file_path"]
    ),
)