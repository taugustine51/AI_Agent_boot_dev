import os
from google.genai import types




def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_directory_abs = os.path.abspath(working_directory)

        target_dir = os.path.normpath(os.path.join(working_directory_abs, directory))
        valid_target_dir = os.path.commonpath([working_directory_abs, target_dir]) == working_directory_abs
    
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
    
        files_info = []
        for item in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item)
            item_size = os.path.getsize(item_path)
            item_is_dir = os.path.isdir(item_path)
            files_info.append(
                f'- {item}: file_size={item_size} bytes, is_dir={item_is_dir}'
            )
        return "\n".join(files_info)
    except Exception as e:
        return f"Error : {e}"
    


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
 

    
    #return (f'''Success: "{directory}" is within the working directory
 #           '''
 #           )

#os.listdir(): List the contents of a directory
#os.path.isdir(): Check if a path points to an existing directory
#os.path.getsize(): Get the size of a file (in bytes)
#.join(): Join a list of strings together with a given separator