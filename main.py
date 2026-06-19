import os
from dotenv import load_dotenv
from google import genai




def main():
    print("Hello from ai-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")  
    if api_key == None:
        raise RuntimeError("no api_key!")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents="Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    )

    #getting usage
    metadata = response.usage_metadata
    if metadata == None:
        raise RuntimeError("no usage metadate property!")
    print(f"User prompt: {metadata.prompt_token_count}")
    print(f"Prompt tokens: {metadata.candidates_token_count}")
    print(f"Response tokens: {metadata.total_token_count}")

    #printing response
    print(f"Response:\n{response.text}")





if __name__ == "__main__":
    main()
