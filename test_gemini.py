import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def test_gemini():
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        # Try a few common names to avoid 404
        for model_name in ['gemini-2.0-flash', 'models/gemini-2.0-flash', 'gemini-1.5-flash', 'models/gemini-1.5-flash', 'gemini-pro', 'models/gemini-pro']:
            try:
                print(f"Trying model: {model_name}...")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content("Hello")
                print(f"Success with {model_name}!")
                print(response.text)
                return
            except Exception as e:
                print(f"Failed {model_name}: {e}")
                continue
        print("No supported Gemini models found.")
    except Exception as e:
        print(f"Configuration Error: {e}")

if __name__ == "__main__":
    test_gemini()
