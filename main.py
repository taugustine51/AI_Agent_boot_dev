import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions
from functions.call_function import call_function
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

    MAX_ITERATIONS = 20

    for _ in range(MAX_ITERATIONS):

        response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt)
        )
    
        function_calls = response.function_calls

    
    
    

        if function_calls:
            # Adding model's function call request to conversation history
            if not response.candidates:
                raise Exception("Error: Model response has no candiates!")
            
            model_content = response.candidates[0].content
            if model_content is None:
                raise Exception("Error: Model response candiate has no content!")
            
            messages.append(model_content)

            function_response_parts = []
            
            for function_call in function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)

                if not function_call_result.parts:
                    raise Exception("Error: call_function returned a Content object with no parts!")
            
                function_response = function_call_result.parts[0].function_response

                if function_response.response is None:
                    raise Exception("Error: call_function returned a part with no function_response!")
                
                if function_response.response is None:
                    raise Exception("Error: function_response.response is None!")
            
                function_response_parts.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            # adding all function results back into conversation history
            messages.append(
                types.Content(
                    role="tool",
                    parts=function_response_parts,
                )
            )
            continue
        #no function calls means model is done and has final answer
        print(response.text)
        break

    else:
        raise Exception("Error: Agent reached max iterations without producing final answer")

    

    
    #getting usage
    metadata = response.usage_metadata
    if metadata == None:
        raise RuntimeError("no usage metadate property!")
    if args.verbose:

        print(f"User prompt: {metadata.prompt_token_count}")
        print(f"Prompt tokens: {metadata.candidates_token_count}")
        print(f"Response tokens: {metadata.total_token_count}")

    #printing response
        print(f"Response:\n{response.text}")
    else:
        print(f"Response:\n{response.text}")




if __name__ == "__main__":
    main()





#response = client.models.generate_content(
#model='gemini-2.5-flash',
#contents=messages   
#)