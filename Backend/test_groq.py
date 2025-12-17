# test_groq.py
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env file
load_dotenv()

# Get the API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found in .env file")
    exit(1)

print(f"API Key found: {api_key[:10]}...")

# Initialize Groq client
client = Groq(api_key=api_key)

# Test with a simple completion
try:
    response = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Hello, how are you?"
            }
        ],
        # 👇 Replace with a currently available model:
        model="llama-3.3-70b-versatile",  # Recommended, powerful model
        # model="llama-3.2-3b-preview",  # Faster, lighter alternative
        # model="mixtral-8x7b-32768",    # Another good option
    )
    
    print("Success! Response from Groq:")
    print(response.choices[0].message.content)
    
except Exception as e:
    print(f"Error: {e}")
    print("Make sure your API key is valid and you have internet connection")