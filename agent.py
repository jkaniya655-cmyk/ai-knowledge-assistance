import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import calculator, get_current_datetime, days_between_dates
from document_tools import (
    list_documents,
    read_document_text,
    summarize_document,
    extract_details,
)

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_STEPS = 8  # safety limit so the agent can never loop forever

SYSTEM_INSTRUCTION = """You are a helpful AI agent with tools.
- Use get_current_datetime whenever you need today's date. Never guess it.
- Use calculator for ALL math. Never calculate in your head.
- Use days_between_dates to count days between two dates.
- Use list_documents to see which files exist before opening one.
- Use summarize_document to summarize a file, and extract_details to find
  people, organizations, dates, amounts and action items in a file.
- Use read_document_text when you need the exact text of a file.
- Only use information that comes from tools or from the user. Do not invent facts.
- Break big tasks into steps and use the result of one tool in the next.
- If a tool returns an error, read the message and try again with corrected
  inputs, or tell the user clearly what went wrong.
- When all steps are done, give the user a short, clear final answer."""

# Tool name -> real Python function
TOOL_MAP = {
    "calculator": calculator,
    "get_current_datetime": get_current_datetime,
    "days_between_dates": days_between_dates,
    "list_documents": list_documents,
    "read_document_text": read_document_text,
    "summarize_document": summarize_document,
    "extract_details": extract_details,
}


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found. Check task4/.env")
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=60000),
    )


def run_tool(name, args):
    """Runs one tool safely. Never crashes, always returns a dictionary."""
    function = TOOL_MAP.get(name)
    if function is None:
        return {"status": "error", "message": f"Unknown tool: {name}"}
    try:
        return function(**args)
    except Exception as error:
        return {"status": "error", "message": f"Tool failed: {error}"}


def run_agent(user_request):
    """Runs the agent. Returns (final_answer, steps)."""
    client = get_client()
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=list(TOOL_MAP.values()),
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    # The conversation so far. It grows with every step.
    contents = [types.Content(role="user", parts=[types.Part(text=user_request)])]
    steps = []

    for step_number in range(1, MAX_STEPS + 1):
        response = client.models.generate_content(
            model=MODEL, contents=contents, config=config
        )

        # No tool requested means Gemini has the final answer
        if not response.function_calls:
            return response.text, steps

        # Remember what Gemini said (its tool request)
        contents.append(response.candidates[0].content)

        # Run each requested tool and collect the results
        result_parts = []
        for call in response.function_calls:
            args = dict(call.args) if call.args else {}
            result = run_tool(call.name, args)
            steps.append(
                {"step": step_number, "tool": call.name, "inputs": args, "output": result}
            )
            result_parts.append(
                types.Part.from_function_response(name=call.name, response=result)
            )

        # Give the results back to Gemini
        contents.append(types.Content(role="user", parts=result_parts))

    return "Stopped: the agent reached the maximum number of steps.", steps


if __name__ == "__main__":
    request = (
        "List the available documents, summarize sample.txt, "
        "and tell me how many days are left from today until 2026-12-19."
    )
    print("Request:", request)
    print("-" * 50)

    answer, steps = run_agent(request)

    for s in steps:
        print(f"Step {s['step']}: used {s['tool']}")
        print(f"   inputs : {s['inputs']}")
        print(f"   output : {str(s['output'])[:200]}")

    print("-" * 50)
    print("Final answer:", answer)