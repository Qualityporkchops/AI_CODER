import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import system_prompt
from call_function import available_functions, call_function
from config import max_count

def main():
    load_dotenv()
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in environment")
    client = genai.Client(api_key=api_key)
    
    
    if len(sys.argv) < 2:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)
    
    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)
    
    user_prompt = " ".join(args)
    
    if  verbose:
        print(f"User prompt: {user_prompt}")
    
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]
    
    count = 0
    while True:
        count += 1
        if count > max_count:
            sys.exit(1)
        try:
            answer = generate_content(client, messages, verbose)
            if answer:
                print("Response:")
                print(answer)
                break
        except Exception as e:
            print(f"Error in generate_content: {e}")

    
def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model = 'gemini-2.0-flash-001',
        contents = messages,
        config = types.GenerateContentConfig(
            tools=[available_functions], 
            system_instruction=system_prompt
            )
    )
    
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)
    
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")    
    
    if not response.function_calls:
        return response.text
    
    function_responses = []
    for function_call_part in response.function_calls:
        function_call_result = call_function(function_call_part, verbose)
        if (
            not function_call_result.parts
            or not function_call_result.parts[0].function_response
        ):
            raise Exception("empty function call result")
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response.get('result') or function_call_result.parts[0].function_response.response.get('error')}")
        function_responses.append(function_call_result.parts[0])
    messages.append(types.Content(role="user", parts=function_responses))

    if not function_responses:
        raise Exception("no function responses generated, exiting.")

    
if __name__ == "__main__":
    main()
