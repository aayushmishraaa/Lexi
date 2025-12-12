import google.generativeai as genai
from config import settings
import json
import re
from typing import Dict, List, Any, Optional

# Initialize Gemini API - UOIONHHC
if settings.gemini_api_key:
    genai.configure(api_key=settings.gemini_api_key)
    # Use gemini-2.5-flash which is fast and available
    model = genai.GenerativeModel('models/gemini-2.5-flash')
else:
    model = None
    print("WARNING: GEMINI_API_KEY not configured. Please set it in .env file")


class GeminiService:
    """Service for interacting with Gemini API"""
    
    @staticmethod
    def extract_variables(text: str, previous_variables: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        Extract variables from document text using Gemini.
        Supports chunked processing with deduplication.
        """
        
        previous_vars_context = ""
        if previous_variables:
            previous_vars_context = f"\n\nPreviously discovered variables (REUSE these keys if applicable):\n{json.dumps(previous_variables, indent=2)}"
        
        prompt = f"""You are a legal document templating assistant. Your task is to identify reusable fields that should be variables in a template.

Analyze the following legal document text and extract all variable fields:

{text}
{previous_vars_context}

CRITICAL INSTRUCTIONS:
1. Return ONLY valid JSON, no markdown, no explanations
2. Deduplicate logically identical fields - use existing variable keys when applicable
3. Favor domain-generic, snake_case names (e.g., claimant_full_name, policy_number, incident_date)
4. For each variable provide: key, label, description, example (from text), required, dtype, regex (optional), enum (optional)
5. Extract metadata: similarity_tags (3-7 keywords for retrieval), doc_type, jurisdiction, file_description
6. Do NOT variabilize statutory text, legal citations, or standard clauses
7. Focus on party-specific facts: names, dates, amounts, addresses, reference numbers, etc.

Return JSON in this exact format:
{{
  "variables": [
    {{
      "key": "claimant_full_name",
      "label": "Claimant's full name",
      "description": "Person or entity raising the claim",
      "example": "Rajesh Kumar",
      "required": true,
      "dtype": "string",
      "regex": null,
      "enum": null
    }}
  ],
  "similarity_tags": ["insurance", "notice", "india"],
  "doc_type": "legal_notice",
  "jurisdiction": "IN",
  "file_description": "Brief description of what this template is for"
}}"""

        try:
            if not model:
                raise Exception("Gemini API not configured. Please set GEMINI_API_KEY in .env file")
            
            response = model.generate_content(prompt)
            
            if not response or not response.text:
                raise Exception("Empty response from Gemini API")
            
            result_text = response.text.strip()
            
            # Clean markdown code blocks if present
            result_text = re.sub(r'^```json\s*', '', result_text)
            result_text = re.sub(r'^```\s*', '', result_text)
            result_text = re.sub(r'\s*```$', '', result_text)
            
            parsed = json.loads(result_text)
            
            # Validate required fields
            if 'variables' not in parsed:
                parsed['variables'] = []
            if 'similarity_tags' not in parsed:
                parsed['similarity_tags'] = []
            if 'doc_type' not in parsed:
                parsed['doc_type'] = 'legal_document'
            if 'jurisdiction' not in parsed:
                parsed['jurisdiction'] = 'unknown'
            if 'file_description' not in parsed:
                parsed['file_description'] = 'Legal document template'
                
            return parsed
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error in extract_variables: {e}")
            print(f"Response text: {result_text[:500] if 'result_text' in locals() else 'No response'}")
            return {
                "variables": [],
                "similarity_tags": [],
                "doc_type": "unknown",
                "jurisdiction": "unknown",
                "file_description": "Error: Invalid JSON response from AI"
            }
        except Exception as e:
            print(f"Error in extract_variables: {e}")
            import traceback
            traceback.print_exc()
            return {
                "variables": [],
                "similarity_tags": [],
                "doc_type": "unknown",
                "jurisdiction": "unknown",
                "file_description": f"Error: {str(e)}"
            }
    
    @staticmethod
    def templatize_document(text: str, variables: List[Dict]) -> str:
        """
        Convert document text to template format by replacing variable values with {{key}} placeholders.
        """
        
        variable_keys = [v['key'] for v in variables]
        variable_examples = {v['key']: v['example'] for v in variables if v.get('example')}
        
        prompt = f"""You are a document templating system. Convert the following document into a template by replacing variable values with placeholders.

Original document:
{text}

Variables to replace:
{json.dumps(variables, indent=2)}

INSTRUCTIONS:
1. Replace each variable's value in the text with {{{{variable_key}}}}
2. Preserve all other text exactly as is, including formatting, punctuation, and structure
3. Use double curly braces: {{{{key}}}} not {{key}}
4. Return ONLY the templatized document text, no JSON, no explanations
5. Do NOT add YAML front-matter, just the body text

Example: If text contains "Rajesh Kumar" and there's a variable with key "claimant_full_name", replace it with {{{{claimant_full_name}}}}
"""

        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error in templatize_document: {e}")
            return text
    
    @staticmethod
    def find_matching_template(user_query: str, templates: List[Dict]) -> Dict[str, Any]:
        """
        Find the best matching template for a user query using Gemini.
        """
        
        templates_info = []
        for t in templates:
            templates_info.append({
                "template_id": t.get("template_id"),
                "title": t.get("title"),
                "file_description": t.get("file_description"),
                "doc_type": t.get("doc_type"),
                "jurisdiction": t.get("jurisdiction"),
                "similarity_tags": t.get("similarity_tags", [])
            })
        
        prompt = f"""You are a legal template matching assistant. Given a user's request, find the best matching template.

User request: "{user_query}"

Available templates:
{json.dumps(templates_info, indent=2)}

INSTRUCTIONS:
1. Return ONLY valid JSON, no markdown
2. Analyze the user request and find the best matching template
3. Return the template_id of the best match with a confidence score (0.0 to 1.0)
4. Include a brief justification (1-2 sentences)
5. If confidence < 0.6, set template_id to null
6. Also return 2-3 alternative template_ids if applicable

Return JSON in this format:
{{
  "best_match": {{
    "template_id": "tpl_xxx" or null,
    "confidence": 0.85,
    "justification": "This template matches because..."
  }},
  "alternatives": ["tpl_yyy", "tpl_zzz"]
}}"""

        try:
            response = model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Clean markdown code blocks
            result_text = re.sub(r'^```json\s*', '', result_text)
            result_text = re.sub(r'^```\s*', '', result_text)
            result_text = re.sub(r'\s*```$', '', result_text)
            
            return json.loads(result_text)
        except Exception as e:
            print(f"Error in find_matching_template: {e}")
            return {
                "best_match": {"template_id": None, "confidence": 0.0, "justification": "Error matching templates"},
                "alternatives": []
            }
    
    @staticmethod
    def generate_questions(variables: List[Dict], user_query: str = "") -> List[Dict]:
        """
        Generate human-friendly questions for missing variables.
        """
        
        prompt = f"""You are a conversational assistant helping draft a legal document. Generate clear, polite questions for each variable.

Variables to ask about:
{json.dumps(variables, indent=2)}

User context: "{user_query}"

INSTRUCTIONS:
1. Return ONLY valid JSON array
2. For each variable, create a human-friendly question (not "what is policy_number?")
3. Include format hints where applicable (e.g., "YYYY-MM-DD for dates")
4. Be professional but conversational
5. Order questions logically

Return JSON array:
[
  {{
    "key": "policy_number",
    "question": "What is the insurance policy number exactly as it appears on the policy schedule?",
    "hint": "Usually 8-12 digits"
  }}
]"""

        try:
            response = model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Clean markdown code blocks
            result_text = re.sub(r'^```json\s*', '', result_text)
            result_text = re.sub(r'^```\s*', '', result_text)
            result_text = re.sub(r'\s*```$', '', result_text)
            
            return json.loads(result_text)
        except Exception as e:
            print(f"Error in generate_questions: {e}")
            # Fallback to basic questions
            return [
                {
                    "key": v["key"],
                    "question": f"{v.get('label', v['key'])}?",
                    "hint": v.get("description", "")
                }
                for v in variables
            ]
    
    @staticmethod
    def prefill_variables(user_query: str, variables: List[Dict]) -> Dict[str, str]:
        """
        Try to prefill variables from the user query using Gemini.
        """
        
        prompt = f"""You are extracting information from a user request to prefill template variables.

User request: "{user_query}"

Variables that need values:
{json.dumps(variables, indent=2)}

INSTRUCTIONS:
1. Return ONLY valid JSON object
2. Extract any information from the user query that matches the variables
3. Return a mapping of variable key to extracted value
4. Only include variables where you can confidently extract a value
5. Use proper formats (ISO dates, etc.)

Return JSON:
{{
  "variable_key": "extracted_value"
}}"""

        try:
            response = model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Clean markdown code blocks
            result_text = re.sub(r'^```json\s*', '', result_text)
            result_text = re.sub(r'^```\s*', '', result_text)
            result_text = re.sub(r'\s*```$', '', result_text)
            
            return json.loads(result_text)
        except Exception as e:
            print(f"Error in prefill_variables: {e}")
            return {}
