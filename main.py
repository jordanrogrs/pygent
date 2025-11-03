import os, sys
from dotenv import load_dotenv
from google import genai

def main(*argv):
    if len(sys.argv) != 2:
        print('Usage: main.py "prompt"')
        sys.exit(1)
    
    model = "gemini-2.0-flash-001"
    prompt = sys.argv[1]

    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(model=model, contents=prompt)

    metadata = response.usage_metadata

    print(response.text)
    print(f"Prompt tokens: {metadata.prompt_token_count}")
    print(f"Response tokens: {metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
