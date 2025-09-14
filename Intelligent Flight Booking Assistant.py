import os
import random
from openai import OpenAI
import gradio as gr
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the OpenAI API key from environment variables
# Make sure to set your OPENAI_API_KEY in a .env file
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("No OpenAI API key found. Please set it in your .env file.")

# Initialize the OpenAI client
client = OpenAI(api_key=api_key)

# --- Tool Functions ---

def get_ticket_price():
    """
    Retrieves a random ticket price.
    """
    return f"The ticket price is ${random.randint(300, 1000)}."

def book_flight(name: str, email: str):
    """
    Books a flight with the given name and email.
    """
    return f"Flight booked for {name} with email {email}."

# --- Main Chat Logic ---

def chat_logic(message, history):
    """
    Handles the main chat logic, including tool calls.
    """
    history_openai_format = []
    for human, assistant in history:
        history_openai_format.append({"role": "user", "content": human })
        history_openai_format.append({"role": "assistant", "content":assistant})
    history_openai_format.append({"role": "user", "content": message})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=history_openai_format,
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "get_ticket_price",
                    "description": "Get the price of a flight ticket.",
                    "parameters": {},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "book_flight",
                    "description": "Book a flight with user's name and email.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "The name of the user."},
                            "email": {"type": "string", "description": "The email of the user."},
                        },
                        "required": ["name", "email"],
                    },
                },
            },
        ],
        tool_choice="auto",
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    if tool_calls:
        # For simplicity, we handle one tool call at a time
        tool_call = tool_calls[0]
        function_name = tool_call.function.name
        function_args = eval(tool_call.function.arguments)

        if function_name == "get_ticket_price":
            function_response = get_ticket_price()
        elif function_name == "book_flight":
            function_response = book_flight(
                name=function_args.get("name"),
                email=function_args.get("email"),
            )
        else:
            function_response = "Unknown function."

        return function_response
    else:
        return response_message.content

# --- Gradio UI ---

iface = gr.ChatInterface(
    fn=chat_logic,
    title="Flight Booker",
    description="Ask me to book a flight or check ticket prices.",
).launch()
