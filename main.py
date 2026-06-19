import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse



def main():
    print("Hello from ai-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")  
    if api_key == None:
        raise RuntimeError("no api_key!")
    

    #parser
    parser = argparse.ArgumentParser(
        description="Ask gemini a question from command line!"
    )
    parser.add_argument(
        "user_prompt",
        type=str,
        help="prompt/question you want to send to Gemini"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    args = parser.parse_args()

    #storing a list of messages in conversation and passing "role" appropriately

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]


    #prompt n shit
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=messages   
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
