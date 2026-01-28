from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import re
import google.generativeai as genai
from PIL import Image
import pandas as pd
import io
import os
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI(
    title="SkinAI Inference API (Gemini Powered)",
    description="Clinical decision-support for human skin disease detection and localization using Gemini API.",
    version="1.2.0"
)


# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Key from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# DB Configuration from environment
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "human_skin_disease_kb"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "Hassan@123")
}

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
        return conn
    except Exception as e:
        print(f"Database connection failed: {e}")
        return None

@app.get("/", tags=["System"])
async def health_check():
    """
    Returns the server status and API information.
    """
    return {
        "status": "online",
        "api_name": "SkinAI Inference API",
        "version": "1.2.0",
        "documentation": "/docs"
    }

@app.get("/knowledge-base", tags=["System"])
async def list_knowledge_base():
    """
    Lists all diseases available in the knowledge base (PostgreSQL with CSV fallback).
    """
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("SELECT disease_name FROM skin_diseases")
            diseases = [row['disease_name'] for row in cur.fetchall()]
            cur.close()
            conn.close()
            return {
                "source": "PostgreSQL",
                "available_diseases": list(set(diseases))
            }
        except Exception as e:
            print(f"DB Query failed: {e}")
    
    # Fallback to CSV
    kb_path = os.path.join("knowledge_base", "Human_Skin_Disease_Dataset.csv")
    if not os.path.exists(kb_path):
        return {"error": "Knowledge base not found", "available_diseases": []}
    
    try:
        df = pd.read_csv(kb_path)
        diseases = df['Disease_Name'].unique().tolist()
        return {
            "source": "CSV (Fallback)",
            "available_diseases": diseases
        }
    except Exception as e:
        return {"error": f"Failed to read KB: {str(e)}", "available_diseases": []}

class BoundingBox(BaseModel):
    disease_label: str
    x_min: int
    y_min: int
    x_max: int
    y_max: int

class DiseaseAssessment(BaseModel):
    primary_diagnosis: str
    differential_diagnosis: List[str]
    severity: str
    affected_percentage: str
    visual_symptoms: str

class ExplainableAI(BaseModel):
    key_visual_indicators: str
    confidence_level: str

class ClinicalRisk(BaseModel):
    risk_level: str
    recommendation: str

class SkinReport(BaseModel):
    skin_status: str
    disease_assessment: Optional[DiseaseAssessment] = None
    explainable_ai: Optional[ExplainableAI] = None
    clinical_risk: Optional[ClinicalRisk] = None
    bounding_box: Optional[BoundingBox] = None

class QAResponse(BaseModel):
    classification: str
    explanation: str

# Helper for Knowledge Base Search
def get_recommendation_from_kb(disease_name: str):
    # Try DB first
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            # Search using similarity or exact match
            cur.execute("SELECT human_friendly_treatment FROM skin_diseases WHERE disease_name ILIKE %s LIMIT 1", (f"%{disease_name}%",))
            row = cur.fetchone()
            cur.close()
            conn.close()
            if row:
                return row['human_friendly_treatment']
        except Exception as e:
            print(f"DB Recommendation query failed: {e}")

    # Fallback to CSV
    kb_path = os.path.join("knowledge_base", "Human_Skin_Disease_Dataset.csv")
    if not os.path.exists(kb_path):
        return None
    
    try:
        df = pd.read_csv(kb_path)
        match = df[df['Disease_Name'].str.contains(disease_name, case=False, na=False)]
        if not match.empty:
            return match.iloc[0]['Recommendation']
    except Exception as e:
        print(f"Error reading CSV KB: {e}")
    return None

def get_gemini_model(api_key: str):
    try:
        genai.configure(api_key=api_key)
        # Try a few common names to avoid 404. Focusing on 2.0-flash-exp as it worked in diagnostics.
        for model_name in ['gemini-2.0-flash', 'models/gemini-2.0-flash', 'gemini-2.0-flash-exp', 'models/gemini-2.0-flash-exp', 'gemini-1.5-flash', 'models/gemini-1.5-flash']:
            try:
                model = genai.GenerativeModel(model_name)
                return model
            except:
                continue
        raise Exception("No supported Gemini models found.")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gemini Configuration Error: {str(e)}")

# Section 1: QA Analysis Section
@app.post("/analyze/qa", response_model=QAResponse, tags=["Analysis"])
async def get_qa_analysis(
    user_prompt: str = Form(...), 
    image: UploadFile = File(...)
):
    """
    Processes a clinical QA prompt and an uploaded image using Gemini API.
    Returns a strict JSON classification and one-line explanation.
    """
    model = get_gemini_model(GEMINI_API_KEY)
    
    img_data = await image.read()
    img = Image.open(io.BytesIO(img_data))
    
    prompt = (
        f"Role: You are a human skin verification and health classification AI. "
        f"Task: {user_prompt}. Analyze the image and determine the classification. "
        "Strict Classification Labels (MANDATORY): "
        "1. Not Human Skin (if image is fruit, object, animal, etc.) "
        "2. Healthy Human Skin (if human skin is present and normal) "
        "3. Diseased Human Skin (if human skin is present and abnormal) "
        "\nOutput Rules: "
        "- Return STRICT JSON ONLY. "
        "- Max one short sentence explanation. "
        "- No markdown formatting. "
        "- Schema: {\"classification\": \"Label\", \"explanation\": \"One line explanation\"}"
    )
    
    try:
        response = model.generate_content([prompt, img])
        output = response.text
        
        # Parse JSON output
        try:
            json_str = re.sub(r'```json\s*|\s*```', '', output).strip()
            data = json.loads(json_str)
            return QAResponse(**data)
        except Exception as parse_err:
            # Fallback if Gemini fails JSON format but gives text
            classification = "Not Human Skin"
            if "Diseased" in output: classification = "Diseased Human Skin"
            elif "Healthy" in output: classification = "Healthy Human Skin"
            
            return QAResponse(
                classification=classification,
                explanation=output[:100].replace("\n", " ") # Truncated fallback
            )
            
    except Exception as e:
        if "429" in str(e) or "quota" in str(e).lower():
            raise HTTPException(status_code=429, detail="Gemini API Quota Exceeded. Please wait or use a different API key.")
        raise HTTPException(status_code=500, detail=f"Gemini Analysis Error: {str(e)}")

# Section 3: Bounding Box Generation Section
@app.post("/analyze/bounding-box", response_model=Optional[BoundingBox], tags=["Analysis"])
async def process_bounding_box(
    user_prompt: str = Form(...),
    image: UploadFile = File(...)
):
    """
    Asks Gemini to locate the diseased region and returns coordinates.
    Prompt should be something like 'Locate the psoriasis patch in this image'.
    Returns: [x_min, y_min, x_max, y_max] in 0-1000 scale.
    """
    model = get_gemini_model(GEMINI_API_KEY)
    
    img_data = await image.read()
    img = Image.open(io.BytesIO(img_data))
    
    prompt = (
        f"Analyze this image: {user_prompt}. "
        "Locate the primary diseased area. Return ONLY the coordinates and label in this format: "
        "'Label: [Disease Name], Coordinates: [x_min, y_min, x_max, y_max]'. "
        "Coordinates should be integers from 0 to 1000 representing the bounding box."
    )
    
    response = model.generate_content([prompt, img])
    output = response.text
    
    # Extract data using regex
    label_match = re.search(r'Label:\s*([^,]+)', output)
    coord_match = re.search(r'\[\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\]', output)
    
    if coord_match:
        coords = [int(x) for x in coord_match.groups()]
        label = label_match.group(1).strip() if label_match else "Diseased Region"
        return BoundingBox(
            disease_label=label,
            x_min=coords[0],
            y_min=coords[1],
            x_max=coords[2],
            y_max=coords[3]
        )
    
    raise HTTPException(status_code=500, detail=f"Gemini failed to return valid coordinates. Output was: {output}")

# Section 2: JSON Report Generation Section
@app.post("/analyze/report", response_model=SkinReport, tags=["Reporting"])
async def generate_json_report(
    image: UploadFile = File(...),
    custom_prompt: Optional[str] = Form(None)
):
    """
    Directly generates a structured clinical JSON report using Gemini API.
    A custom prompt can be provided, otherwise a default schema-enforcer is used.
    """
    model = get_gemini_model(GEMINI_API_KEY)
    
    img_data = await image.read()
    img = Image.open(io.BytesIO(img_data))
    
    default_prompt = (
        "Analyze this human skin image and generate a STRICT JSON report following this schema: "
        "{"
        "  'skin_status': 'Healthy Human Skin' or 'Diseased Human Skin',"
        "  'disease_assessment': {'primary_diagnosis': '', 'differential_diagnosis': [], 'severity': '', 'affected_percentage': '', 'visual_symptoms': ''},"
        "  'explainable_ai': {'key_visual_indicators': '', 'confidence_level': ''},"
        "  'clinical_risk': {'risk_level': '', 'recommendation': ''},"
        "  'bounding_box': {'disease_label': '', 'x_min': 0, 'y_min': 0, 'x_max': 0, 'y_max': 0}"
        "}. "
        "If healthy, omit disease_assessment, clinical_risk, and bounding_box. "
        "Return ONLY the JSON object. No markdown, no explanations."
    )
    
    prompt = custom_prompt if custom_prompt else default_prompt
    
    try:
        response = model.generate_content([prompt, img])
    except Exception as e:
        if "429" in str(e) or "quota" in str(e).lower():
            raise HTTPException(status_code=429, detail="Gemini API Quota Exceeded. Please wait or use a different API key.")
        raise HTTPException(status_code=500, detail=f"Gemini Generation Error: {str(e)}")

    try:
        # Clean the output in case Gemini adds markdown backticks
        json_str = re.sub(r'```json\s*|\s*```', '', response.text).strip()
        report_data = json.loads(json_str)
        
        # Enrich recommendation from Knowledge Base if disease identified
        if "disease_assessment" in report_data and report_data["disease_assessment"]:
            disease = report_data["disease_assessment"].get("primary_diagnosis")
            if disease:
                kb_recommendation = get_recommendation_from_kb(disease)
                if kb_recommendation:
                    # Append or replace clinical recommendation
                    current_rec = report_data.get("clinical_risk", {}).get("recommendation", "")
                    report_data["clinical_risk"]["recommendation"] = f"{kb_recommendation} (System Knowledge: {current_rec})" if current_rec else kb_recommendation

        return SkinReport(**report_data)
    except Exception as e:

        raise HTTPException(status_code=500, detail=f"Failed to parse Gemini JSON output: {str(e)}. Raw output: {response.text}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


