import os
from google.genai import types


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        working_directory_abs = os.path.abspath(working_directory)

        target_path = os.path.normpath(os.path.join(working_directory_abs, file_path))
        valid_target_dir = os.path.commonpath([working_directory_abs, target_path]) == working_directory_abs
        if not valid_target_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'      

        parent_dir = os.path.dirname(target_path)

        os.makedirs(parent_dir, exist_ok=True)

        with open(target_path, "w", encoding="utf-8") as file:
            file.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


    except Exception as e:
        return f"Error: {e}"

    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file relative to the working directory. Creates parent directories if needed.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write into the file",
            ),
        },
        required=["file_path", "content"],
    ),
)




#    os.path.abspath(): Get an absolute path from a relative path
#    os.path.join(): Join two paths together safely (handles slashes)
 #   os.path.normpath(): Normalize a path (handles things like ..)
#    os.path.commonpath(): Get the common sub-path shared by multiple paths
 #   os.path.isdir(): Check if a path points to an existing directory
 #   os.makedirs(): Create a directory, along with any necessary parent directories (note the optional exist_ok argument)
 #   os.path.dirname(): Get the parent directory of a given path
  #  open(): Open a file for reading or writing
  #  .write(): Write a string to a text file
#
#Example of writing to a file:
#with open(file_path, "w") as f:
   # f.write(content)

