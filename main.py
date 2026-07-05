import os
import argparse
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_functions import available_functions, call_function

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

client = genai.Client(api_key = api_key)
parser = argparse.ArgumentParser(description = "Chatbot")
parser.add_argument("--verbose", action="store_true", help = "Enable verbose output")
parser.add_argument("user_prompt", type = str, help = "User prompt")
args = parser.parse_args()

messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text = args.user_prompt)])
]

for _ in range(20):
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=messages,
        config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0, tools=[available_functions]),
        )   

    if response.usage_metadata is None:
        raise RuntimeError("No response received from the API")

    prompt_tokens = response.usage_metadata.prompt_token_count
    response_tokens = response.usage_metadata.candidates_token_count

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    function_call_results = []
    if response.function_calls:
        for function_call in response.function_calls:
            # 1. Run the custom call_function we just built!
            result = call_function(function_call, args.verbose)
            
            # 2. Check if everything came back safely
            if (
                not result.parts
                or not result.parts[0].function_response
                or not result.parts[0].function_response.response
            ):
                raise Exception(f"Empty function response for {function_call.name}")
                
            # 3. If verbose, print the internal result
            if args.verbose:
                print(f"-> {result.parts[0].function_response.response}")
            
            # 4. Save the result part to our list
            function_call_results.append(result.parts[0])

    if response.function_calls is None:
        print(f"{response.text}")
        break

    messages.append(types.Content(role="user", parts=function_call_results))

if _ == 19:
    print("Maximum iterations reached. Stopping the loop.")
    sys.exit(1)


