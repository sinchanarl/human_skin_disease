import os
from dotenv import load_dotenv
import google.generativeai as genai
import traceback

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def check_quota():
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model_name = 'models/gemini-2.0-flash-exp'
        print(f"Testing specific model: {model_name}")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("test")
        print("Success!")
    except Exception as e:
        print("\n--- ERROR DETAILS ---")
        print(e)
        # Check if 'quota' or 'limit' is in the error
        if 'quota' in str(e).lower() or '429' in str(e) or 'exhausted' in str(e).lower():
            print("\nCONFIRMED: You have reached your Gemini API Quota Limit.")
        else:
            print("\nOTHER ERROR: see above.")

if __name__ == "__main__":
    check_quota()
