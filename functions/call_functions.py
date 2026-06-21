from google.genai import types
from functions.get_files_info import file_info_ai

available_functions = types.Tool(
    function_declarations=[file_info_ai()],
)