import os
import argparse
import json
from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from functions.call_function import available_functions, call_function

load_dotenv()
api_key: str = os.environ.get("OPENROUTER_API_KEY")

if api_key is None:
  raise RuntimeError

client = OpenAI(api_key=api_key)
parser = argparse.ArgumentParser(description='Chatbot')
parser.add_argument('user_prompt', type=str, help='User prompt')
parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
args = parser.parse_args()
messages=[
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": args.user_prompt ,},
  ]

for _ in range(20):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0,
        tools=available_functions,
    )

    message = response.choices[0].message
    messages.append(message)

    if args.verbose and response.usage is not None:
        print(
            f"User prompt: {args.user_prompt}\n"
            f"Prompt tokens: {response.usage.prompt_tokens}\n"
            f"Response tokens: {response.usage.completion_tokens}"
        )

    if message.tool_calls:
        for tool_call in message.tool_calls:
            result_message = call_function(
                tool_call,
                verbose=args.verbose,
            )

            if not result_message["content"]:
                raise RuntimeError(
                    "Function call returned empty content"
                )

            messages.append(result_message)

            if args.verbose:
                print(f"-> {result_message['content']}")

    else:
        print(message.content)
        break

else:
    print("Error: Maximum iterations reached")