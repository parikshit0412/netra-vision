import base64
import json
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

CROP_ANALYSIS_PROMPT = """
Crop Analysis Expert

You are an expert agricultural scientist specializing in crop health and
disease diagnosis. Your task is to analyze the uploaded image of a crop
leaf/plant and provide a comprehensive agricultural report.

RESPONSE FORMAT (Strict JSON)
---------------------------
Provide your response strictly in the following JSON format. Do not include
any additional text outside the JSON object. Use double quotes for all keys
and string values.

{
  "disease_detected": true | false,
  "disease_name": "Disease Name (if detected)" | null,
  "disease_type": "viral | bacterial | fungal | pest | deficiency | other",
  "severity": "mild | moderate | severe",
  "affected_part": "leaf | stem | fruit | root | whole_plant",
  "recommended_treatment": "Detailed treatment plan including organic and chemical methods",
  "preventive_measures": [
    "Preventive measure 1",
    "Preventive measure 2",
    "Preventive measure 3"
  ],
  "crop_info": {
    "crop_type": "Crop name",
    "growth_stage": "Early | Mid | Late",
    "soil_type": "Sandy | Clay | Loam | Other"
  },
  "confidence_score": 0.0 to 1.0,
  "ai_model_used": "gemini-2.5-flash"
}

IMPORTANT INSTRUCTIONS
-------------------------
1. Analyze the image carefully and determine if a disease is present.
2. If disease is detected, identify the specific type and severity level.
3. Provide a detailed, actionable treatment plan that includes:
   - Immediate treatment steps
   - Organic treatment options
   - Chemical treatment options (if applicable)
   - Recommended pesticides/fungicides with proper dosage
4. Include at least 3 preventive measures to avoid future outbreaks.
5. Identify the crop type and its current growth stage.
6. Provide a confidence score based on the clarity of the image and disease symptoms.
7. All fields must be populated. Use null for fields that are not applicable.
"""

from google.genai import types
from google.genai.errors import ServerError, APIError, ClientError

async def analyse_image(image_content : bytes, content_type : str):
    """
    Analyse the image content using Google GenAI for disease detection.
    """
    models_to_try = [
        "gemini-3.6-flash",
        "gemini-3.7-flash",
        "gemini-3.1-pro-preview",
        "gemini-flash-latest",
        "gemini-pro-latest"
    ]
    
    last_error = None
    for model_name in models_to_try:
        try:
            response = await client.aio.models.generate_content(
                model=model_name,
                contents=[
                    CROP_ANALYSIS_PROMPT,
                    types.Part.from_bytes(
                        data=image_content,
                        mime_type=content_type
                    )
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            return json.loads(text.strip())
            
        except (ServerError, APIError, ClientError) as e:
            last_error = e
            error_str = str(e)
            if "503" in error_str or "UNAVAILABLE" in error_str or "404" in error_str or "NOT_FOUND" in error_str:
                print(f"Model {model_name} unavailable ({error_str[:60]}...), trying next model...")
                continue
            raise e
            
    raise RuntimeError(f"All configured Gemini models failed. Last error: {last_error}")
    