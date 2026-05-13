import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("API key not found in environment variables")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    function_results = []
    client = genai.Client(api_key=api_key)
    for _ in range(10):
        response = client.models.generate_content(
            model='gemini-2.5-flash', contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            )
        )
        candidate_responses = response.candidates
        for candidate_response in candidate_responses:
            messages.append(candidate_response.content)

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            if not response.usage_metadata:
                raise RuntimeError("Usage metadata not found in response")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        if not response.function_calls or response.function_calls == None:
            print(f"Response:\n{response.text}")
            exit(0)
        else:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call)

                if not function_call_result.parts or function_call_result.parts == None:
                    raise RuntimeError("Function call result parts not found in response")
                if function_call_result.parts[0].function_response == None:
                    raise RuntimeError("Function response not found in function call result")
                if function_call_result.parts[0].function_response.response == None:
                    raise RuntimeError("Function response content not found in function call result")
                if args.verbose:
                    print(f"->  {function_call_result.parts[0].function_response.response}")
                function_results.append(function_call_result.parts[0].function_response.response)
        parts = []
        for fr in function_results:
            if isinstance(fr, dict) and "result" in fr:
                text = str(fr["result"])
            else:
                text = str(fr)
            parts.append(types.Part(text=text))
        messages.append(types.Content(role="user", parts=parts))

    print(f"iteration complete, no response from model, exiting.")
    exit(1)

if __name__ == "__main__":
    main()
