import os
from google.genai import types

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_directory_abs = os.path.abspath(working_directory)

        target_path = os.path.normpath(os.path.join(working_directory_abs, file_path))
        valid_target_dir = os.path.commonpath([working_directory_abs, target_path]) == working_directory_abs
        if not valid_target_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        

        MAX_CHARS = 10000

        with open(target_path, "r", encoding="utf-8") as file:
            file_content = file.read(MAX_CHARS)

            extra_content = file.read(1)

            if extra_content:
                file_content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return file_content


    except Exception as e:
        return f"Error: {e}"
    

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the contents of a file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
        required=["file_path"],
    ),
)




#os.path.abspath(): Get an absolute path from a relative path
#os.path.join(): Join two paths together safely (handles slashes)
#os.path.normpath(): Normalize a path (handles things like ..)
#os.path.commonpath(): Get the common sub-path shared by multiple paths
#os.path.isfile(): Check if a path points to an existing regular file
#open(): Open a file for reading or writing
#.read(): Read a text file to a string, optionally specifying a maximum number of characters

#example of reading up to a certain number of characters from a text file:
#MAX_CHARS = 10000

#with open(file_path, "r") as f:
#    file_content_string = f.read(MAX_CHARS)

#the with statement automatically closes the file for us when the block finishes