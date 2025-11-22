import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions, call_function
from config import MAX_PROMPTS

def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print('Usage: main.py "prompt"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    
    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    i = 0
    while True:
        i += 1
        if i > MAX_PROMPTS:
            print(f"Maximum iterations ({MAX_PROMPTS}) reached.")
            sys.exit(1)

        try:
            final_response = generate_content(client, messages, verbose)
            if final_response:
                print("Final response:")
                print(final_response)
                break
        except Exception as e:
            print(f"Error: {e}")

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001", 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )

    metadata = response.usage_metadata
    functions = response.function_calls
    candidates = response.candidates

    if verbose:
        print(f"Prompt tokens: {metadata.prompt_token_count}")
        print(f"Response tokens: {metadata.candidates_token_count}")

    if candidates:
        for candidate in candidates:
            messages.append(candidate.content)

    if not functions:
        return response.text
    
    function_responses = []
    for function in functions:
        function_result = call_function(function, verbose)
        if not function_result.parts:
            raise Exception("Function response has no parts")
        if not function_result.parts[0].function_response:
            raise Exception("Function response missing function_response")
        if not function_result.parts[0].function_response.response:
            raise Exception("Function response missing function_response.response")
        if verbose:
             print(f"-> {function_result.parts[0].function_response.response}")
        function_responses.append(function_result.parts[0])

        if not function_responses:
             raise Exception("No function responses generated.")
        
        messages.append(types.Content(role="user", parts=function_responses))

if __name__ == "__main__":
    main()
