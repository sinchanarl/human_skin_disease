import google.generativeai as genai
from PIL import Image
import os

def run_gemini_qa_training(image_path, user_prompt, api_key):
    """
    Demonstrates using Gemini to generate clinical QA pairs and analysis.
    In the context of 'training', this acts as a prompt-tuning or 
    few-shot inference logic for clinical dermatology.
    """
    print(f"--- Running Gemini QA Analysis for Skin Disease ---")
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')

    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return

    img = Image.open(image_path)
    
    # System Instruction for Clinical QA
    prompt = (
        '''Role:
You are a human skin verification and health classification AI.
Task: Analyze the provided image and perform classification.

Strict Classification Labels (MANDATORY):
1. Not Human Skin
2. Healthy Human Skin
3. Diseased Human Skin

Output Rules:
- Return STRICT JSON ONLY.
- Max one short sentence explanation.
- No markdown formatting.
- Schema: {"classification": "Label", "explanation": "One line explanation"}
''' )
    
    import json
    import re
    print(f"Processing clinical prompt for: {image_path}...")
    response = model.generate_content([prompt, img])
    output = response.text
    
    try:
        json_str = re.sub(r'```json\s*|\s*```', '', output).strip()
        result = json.loads(json_str)
        print("\n[Gemini QA Result (JSON)]:")
        print(json.dumps(result, indent=2))
        return result
    except:
        print("\n[Gemini QA Result (Raw Text)]:")
        print(output)
        return {"classification": "Unknown", "explanation": output}

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Example usage for checking logic
    # Replace with real path and API key when running
    IMAGE_SAMPLE = "skin_lesion.jpg"
    USER_QUERY = "Analyze the borders and color distribution of this mole."
    API_KEY = os.getenv("GEMINI_API_KEY")
    
    print(f"Note: API Key loaded from environment: {'Yes' if API_KEY else 'No'}")
    # run_gemini_qa_training(IMAGE_SAMPLE, USER_QUERY, API_KEY)

