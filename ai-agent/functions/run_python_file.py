import os
import subprocess

from google.genai import types
from google.genai.types import Tool


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        if os.path.commonpath([working_dir_abs, target_path]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_path]
        if args != None:
            command.extend(args)
        subbedcommand = subprocess.run(
            command,
            cwd=working_dir_abs,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30,
        )
        error_report = []
        if subbedcommand.returncode != 0:
            exit_code = f"Process exited with code {subbedcommand.returncode}"
            error_report.append(exit_code)
        if subbedcommand.stdout == "" and subbedcommand.stderr == "":
            no_output = "No output produced"
            error_report.append(no_output)
        if subbedcommand.stdout != "":
            stdout_string = f"STDOUT:\n{subbedcommand.stdout}"
            error_report.append(stdout_string)
        if subbedcommand.stderr != "":
            stderr_string = f"STDERR:\n{subbedcommand.stderr}"
            error_report.append(stderr_string)
        return "\n".join(error_report)

    except Exception as e:
        return f"Error: executing Python file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a predefined python function",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the python function to be run that may be passed with arguments specific to the function, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to be passed with the function if necessary for the function",
                ),
            ),
        },
    ),
)
