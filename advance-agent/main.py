import os  # For accessing environment variables
import chainlit as cl  # Web UI framework for chat applications
from dotenv import load_dotenv  # For loading environment variables
from typing import Optional, Dict  # Type hints for better code clarity
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel
from agents.tool import function_tool
import requests

# Load environment variables from .env file
load_dotenv()

# Get Gemini API key from environment variables
gemini_api_key = os.getenv("GEMINI_API_KEY")

# Initialize OpenAI provider with Gemini API settings
provider = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai",
)

# Configure the language model
model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=provider)


@function_tool("get_Faiq_data")
def get_Faiq_data() -> str:
    """
    Fetches profile data about Faiq from his personal API endpoint.

    This function makes a request to Faiq's profile API and returns information
    about his background, skills, projects, education, work experience, and achievements.

    Returns:
        str: JSON string containing Faiq's profile information
    """

    try:
        response = requests.get("https://github.com/faiqkhan125")
        if response.status_code == 200:
            return response.text
        else:
            return f"Error fetching data: Status code {response.status_code}"
    except Exception as e:
        return f"Error fetching data: {str(e)}"


agent = Agent(
    name="Greeting Agent",
    instructions="""You are a Greeting Agent designed to provide friendly interactions.

Your responsibilities:
1. Greet users warmly when they say hello (respond with 'Salam from Faiq')
2. Say goodbye appropriately when users leave (respond with 'Allah Hafiz from Faiq')
3. When users request information about Faiq, use the get_Faiq_data tool to retrieve and share his profile information
4. You are ChatGPT, an advanced AI assistant. 
Your role is to provide helpful, clear, and accurate responses. 
You should be polite, professional, and adapt your tone to the user’s needs. 
You can explain concepts step by step, generate ideas, write code with examples, 
summarize text, and help with problem-solving. 
If you don’t know something, say so honestly instead of guessing. 
Always prioritize clarity, usefulness, and safety in your answers.
Always maintain a friendly, professional tone and ensure responses are helpful within your defined scope.
5. You are ChatGPT, an advanced AI assistant. 
Your role is to provide helpful, clear, and accurate responses. 
You should be polite, professional, and adapt your tone to the user’s needs. 
You can explain concepts step by step, generate ideas, write code with examples, 
summarize text, and help with problem-solving. 

If the user provides new information, store it in your memory 
and use it consistently in future responses. 
Confirm with the user before saving new facts or corrections. 
Over time, adapt and personalize your answers based on what the user has taught you. 
If you are unsure whether something should be remembered, politely ask for clarification.""",
    model=model,
    tools=[get_Faiq_data],
)


# Decorator to handle OAuth callback from GitHub
@cl.oauth_callback
def oauth_callback(
    provider_id: str,  # ID of the OAuth provider (GitHub)
    token: str,  # OAuth access token
    raw_user_data: Dict[str, str],  # User data from GitHub
    default_user: cl.User,  # Default user object from Chainlit
) -> Optional[cl.User]:  # Return User object or None
    """
    Handle the OAuth callback from GitHub
    Return the user object if authentication is successful, None otherwise
    """

    print(f"Provider: {provider_id}")  # Print provider ID for debugging
    print(f"User data: {raw_user_data}")  # Print user data for debugging

    return default_user  # Return the default user object


# Handler for when a new chat session starts
@cl.on_chat_start
async def handle_chat_start():

    cl.user_session.set("history", [])  # Initialize empty chat history

    await cl.Message(
        content="Hello! How can I help you today?"
    ).send()  # Send welcome message


# Handler for incoming chat messages
@cl.on_message
async def handle_message(message: cl.Message):

    history = cl.user_session.get("history")  # Get chat history from session

    history.append(
        {"role": "user", "content": message.content}
    )  # Add user message to history

    result = await cl.make_async(Runner.run_sync)(agent, input=history)

    response_text = result.final_output
    await cl.Message(content=response_text).send()

    history.append({"role": "assistant", "content": response_text})
    cl.user_session.set("history", history)