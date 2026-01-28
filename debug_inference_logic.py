import os
from dotenv import load_dotenv
import google.generativeai as genai
from PIL import Image
import io
import traceback

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def get_gemini_model(api_key: str):
    genai.configure(api_key=api_key)
    for model_name in ['gemini-2.0-flash', 'models/gemini-2.0-flash', 'gemini-2.0-flash-exp', 'models/gemini-2.0-flash-exp', 'gemini-1.5-flash', 'models/gemini-1.5-flash']:
        try:
            print(f"Trying model: {model_name}")
            model = genai.GenerativeModel(model_name)
            # Connectivity test
            model.generate_content("test")
            return model
        except Exception as e:
            print(f"Failed {model_name}: {e}")
            continue
    return None

def debug_qa_logic():
    try:
        model = get_gemini_model(GEMINI_API_KEY)
        if not model:
            print("CRITICAL: No models worked.")
            return

        # Create a dummy white image for testing
        img = Image.new('RGB', (100, 100), color = 'white')
        user_prompt = "What is this?"
        
        prompt = f"Role: You are an expert dermatologist. Task: {user_prompt}. Provide a clinical QA analysis based on the image."
        
        print("Sending request to Gemini...")
        response = model.generate_content([prompt, img])
        print("Response received!")
        print(f"Response Text: {response.text}")

    except Exception as e:
        print("\n--- ERROR DETECTED ---")
        traceback.print_exc()

if __name__ == "__main__":
    debug_qa_logic()
