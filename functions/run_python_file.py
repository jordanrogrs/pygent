import os, subprocess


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
        process = subprocess.run(args, timeout=30, capture_output=True, check=True)
        result = f'STDOUT: {process.stdout}\nSTDERR: {process.stderr}'
        if process.returncode != 0:
            return result + f"Process exited with code {process.returncode}"
        if not process.stdout:
            return "No output produced."
        return result
    except Exception as e:
        return f'Error: executing Python file: {e}'

