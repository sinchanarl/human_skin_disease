import google.generativeai as genai
from PIL import Image
import os
import json
import re

def run_gemini_report_training(image_path, api_key, custom_prompt=None):
    """
    Demonstrates using Gemini to generate a structured clinical JSON report.
    This acts as the 'training' logic for enforcing output schema via prompting.
    """
    print(f"--- Running Gemini JSON Report Generation ---")
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')
    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return

    img = Image.open(image_path)
    
    # Default schema-enforcement prompt
    default_prompt = (
        '''Role:
You are an expert Dermatology Decision-Support AI with advanced knowledge in clinical dermatology, medical image analysis, and explainable artificial intelligence. You assist clinicians but do not replace medical professionals.

Task:
Analyze the attached human skin image and determine whether the skin appears Healthy or shows signs of a skin disease. Perform a structured clinical decision-support assessment based only on visible features.

Primary Objectives:

Skin Condition Classification

Determine whether the skin is Healthy or Diseased based strictly on visible symptoms.

Disease Identification

If diseased, identify the most likely primary skin condition.

If multiple conditions appear possible, provide a differential diagnosis list (ranked by likelihood).

If no abnormal signs are visible, return "Healthy".

Severity Assessment

Estimate disease severity (Mild / Moderate / Severe).

Estimate the percentage of visible skin area affected.

Symptom Description

Describe visible features such as:

Color changes

Lesions, rashes, scales, ulcers

Borders, texture, or pattern

Explainable AI Reasoning

Clearly explain which visual cues led to the prediction (pattern, color, shape, distribution).

This explanation must be image-grounded, not speculative.

Clinical Risk Indicator

Classify urgency as:

Low risk (monitor)

Medium risk (clinical consultation advised)

High risk (urgent dermatology evaluation)

Safety & Ethics Constraint

Do not provide a definitive medical diagnosis.

Frame outputs as decision support, not treatment confirmation.

Important Diagnostic Rules:

Base all conclusions only on what is visible in the image.

Do not guess, hallucinate, or infer patient history.

If the image quality or symptoms are unclear, explicitly state "Uncertain – needs clinical evaluation".

Use clear, professional, non-alarming language.

Output Rules:

Output STRICT JSON ONLY

No markdown

No explanations outside JSON

Use medically neutral terminology

Required JSON Format:

{
"skin_info": {
"condition_status": ""
},
"disease_assessment": {
"primary_diagnosis": "",
"differential_diagnosis": [],
"severity": "",
"affected_percentage": "",
"visual_symptoms": ""
},
"explainable_ai": {
"key_visual_indicators": "",
"confidence_level": ""
},
"clinical_risk": {
"risk_level": "",
"recommendation": ""
}
}'''   )
    
    final_prompt = custom_prompt if custom_prompt else default_prompt
    
    print(f"Generating structured report for: {image_path}...")
    response = model.generate_content([final_prompt, img])
    output = response.text
    
    try:
        # Clean markdown formatting if present
        json_str = re.sub(r'```json\s*|\s*```', '', output).strip()
        report_data = json.loads(json_str)
        print("\n[Generated JSON Report]:")
        print(json.dumps(report_data, indent=2))
        return report_data
    except Exception as e:
        print("\n[Parsing Failed]: Gemini did not return valid JSON.")
        print(f"Raw Output: {output}")
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Example usage
    IMAGE_SAMPLE = "skin_lesion.jpg"
    API_KEY = os.getenv("GEMINI_API_KEY")
    
    print(f"Note: API Key loaded from environment: {'Yes' if API_KEY else 'No'}")
    # run_gemini_report_training(IMAGE_SAMPLE, API_KEY)
