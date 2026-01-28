import google.generativeai as genai
from PIL import Image
import os
import re

def run_gemini_bbox_training(image_path, user_prompt, api_key):
    """
    Uses Gemini to detect and localize diseased regions.
    Returns normalized coordinates [x_min, y_min, x_max, y_max].
    """
    print(f"--- Running Gemini Localization for Skin Disease ---")
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')

    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return

    img = Image.open(image_path)
    
    # Prompt for coordinate extraction
    prompt = (
        '''Role:
You are a medical image annotation AI specialized in human skin disease localization for training and inference pipelines.

Task:
Analyze the provided human skin image and determine whether a visibly diseased skin region is present.

Decision Logic (MANDATORY):

If the skin appears healthy or no disease is clearly visible:
→ Return an empty JSON detections list.

If the skin appears diseased:
→ Return STRICT JSON ONLY containing:

The single most visually dominant skin disease

One tight bounding box around the diseased region

Bounding Box Rules:

Generate bounding boxes only on visibly diseased regions.

Output only one bounding box per image.

Ignore minor, secondary, or unclear lesions.

Do not guess hidden or ambiguous regions.

Use tight boxes enclosing only abnormal tissue.

Coordinates must be pixel-based integers.

Disease label must be single and standardized.

Do not include explanations, confidence scores, or markdown.

Coordinate System:

x_min, y_min → top-left corner

x_max, y_max → bottom-right corner

All values must be integers relative to the original image resolution.

Output Rules:

Output STRICT JSON ONLY.

No extra text before or after JSON.

No markdown formatting.

Output must be directly consumable by a Gemini-based training or inference pipeline.

If Skin Is Diseased → Output Format:

{
"detections": [
{
"disease_label": "",
"bounding_box": {
"x_min": 0,
"y_min": 0,
"x_max": 0,
"y_max": 0
}
}
]
}

If Skin Is Healthy → Output Format:

{
"detections": []
}

Allowed Disease Label Examples:
Psoriasis, Acne, Eczema, Melanoma, Vitiligo, Rosacea, Fungal Infection, Bacterial Infection, Viral Rash'''
    )
    
    print(f"Localizing lesion for: {image_path}...")
    response = model.generate_content([prompt, img])
    output = response.text
    
    # Extract coordinates
    match = re.search(r'\[\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\]', output)
    if match:
        coords = [int(x) for x in match.groups()]
        print(f"\n[Detected Bounding Box]: {coords}")
        return coords
    else:
        print("\n[Detection Failed]: Gemini did not return valid coordinates.")
        print(f"Raw Output: {output}")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Example usage for checking logic
    IMAGE_SAMPLE = "skin_lesion.jpg"
    USER_QUERY = "Find the psoriasis plaque on the arm."
    API_KEY = os.getenv("GEMINI_API_KEY")
    
    print(f"Note: API Key loaded from environment: {'Yes' if API_KEY else 'No'}")
    # run_gemini_bbox_training(IMAGE_SAMPLE, USER_QUERY, API_KEY)

