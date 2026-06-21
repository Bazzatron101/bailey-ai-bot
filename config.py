from google.genai import types

MAX_CHARS = 10000

config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)