import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions

def main(*argv):
    load_dotenv()

    if len(sys.argv) < 2:
        print('Usage: main.py "prompt"')
        sys.exit(1)
    
    verbose = "--verbose" in sys.argv

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    
    model = "gemini-2.0-flash-001"
    user_prompt = sys.argv[1]

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    response = client.models.generate_content(
        model=model, 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
            )
        )

    metadata = response.usage_metadata
    functions = response.function_calls

    if functions:
        for function in functions:
            print(f"Calling function: {function.name}({function.args})")
    else: 
        print(response.text)
        if verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {metadata.prompt_token_count}")
            print(f"Response tokens: {metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
