from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import yaml
from datetime import datetime
import json

from database import get_db, init_db, Template, TemplateVariable, Document, Instance
from document_processor import DocumentProcessor
from gemini_service import GeminiService
from exa_service import ExaService
from config import settings

# Initialize FastAPI app - UOIONHHC
app = FastAPI(title="Lexi - Legal Document Assistant")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Services
gemini_service = GeminiService()
exa_service = ExaService()


@app.get("/")
def read_root():
    return {"message": "Lexi API is running", "version": "1.0.0"}


@app.post("/api/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process a legal document to create a template.
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.allowed_extensions)}"
        )
    
    # Read file content
    file_content = await file.read()
    file_size_mb = len(file_content) / (1024 * 1024)
    
    if file_size_mb > settings.max_file_size_mb:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {settings.max_file_size_mb}MB"
        )
    
    try:
        # Extract text from document
        raw_text = DocumentProcessor.extract_text(file.filename, file_content)
        
        # Save document record
        document = Document(
            filename=file.filename,
            mime=file.content_type or "application/octet-stream",
            raw_text=raw_text
        )
        db.add(document)
        db.commit()
        
        # Chunk text for processing
        chunks = DocumentProcessor.chunk_text(raw_text)
        
        # Process first chunk to build initial variable set
        all_variables = []
        metadata = {}
        
        for i, chunk in enumerate(chunks):
            extraction_result = gemini_service.extract_variables(
                chunk,
                previous_variables=all_variables if i > 0 else None
            )
            
            # Merge variables (deduplicate by key)
            existing_keys = {v['key'] for v in all_variables}
            new_vars = [v for v in extraction_result.get('variables', []) if v['key'] not in existing_keys]
            all_variables.extend(new_vars)
            
            # Use metadata from first chunk
            if i == 0:
                metadata = {
                    'similarity_tags': extraction_result.get('similarity_tags', []),
                    'doc_type': extraction_result.get('doc_type', 'unknown'),
                    'jurisdiction': extraction_result.get('jurisdiction', 'unknown'),
                    'file_description': extraction_result.get('file_description', '')
                }
        
        # Templatize the full document
        body_md = gemini_service.templatize_document(raw_text, all_variables)
        
        return {
            "document_id": document.id,
            "filename": file.filename,
            "variables": all_variables,
            "metadata": metadata,
            "preview": body_md[:500] + "..." if len(body_md) > 500 else body_md
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/templates")
def save_template(
    document_id: int = Form(...),
    title: str = Form(...),
    variables: str = Form(...),  # JSON string
    metadata: str = Form(...),  # JSON string
    body_md: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Save a processed document as a template.
    """
    try:
        variables_list = json.loads(variables)
        metadata_dict = json.loads(metadata)
        
        # Generate template ID
        template_id = f"tpl_{title.lower().replace(' ', '_')}_{int(datetime.utcnow().timestamp())}"
        
        # Create template
        template = Template(
            template_id=template_id,
            title=title,
            file_description=metadata_dict.get('file_description', ''),
            doc_type=metadata_dict.get('doc_type', 'unknown'),
            jurisdiction=metadata_dict.get('jurisdiction', 'unknown'),
            similarity_tags=metadata_dict.get('similarity_tags', []),
            body_md=body_md
        )
        db.add(template)
        db.flush()
        
        # Create variables
        for var in variables_list:
            # Convert list/dict examples to JSON string
            example = var.get('example', '')
            if isinstance(example, (list, dict)):
                example = json.dumps(example)
            
            # Convert enum to None if it's the string 'null'
            enum_value = var.get('enum')
            if enum_value == 'null' or enum_value == '':
                enum_value = None
            
            template_var = TemplateVariable(
                template_id=template.id,
                key=var['key'],
                label=var.get('label', var['key']),
                description=var.get('description', ''),
                example=str(example) if example else '',
                required=var.get('required', False),
                dtype=var.get('dtype', 'string'),
                regex=var.get('regex'),
                enum=enum_value
            )
            db.add(template_var)
        
        db.commit()
        db.refresh(template)
        
        # Generate YAML file representation
        yaml_content = generate_yaml_template(template, variables_list)
        
        return {
            "template_id": template.template_id,
            "id": template.id,
            "title": template.title,
            "message": "Template saved successfully",
            "yaml_preview": yaml_content[:500]
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/templates")
def list_templates(db: Session = Depends(get_db)):
    """
    Get all templates.
    """
    templates = db.query(Template).all()
    
    result = []
    for template in templates:
        result.append({
            "id": template.id,
            "template_id": template.template_id,
            "title": template.title,
            "file_description": template.file_description,
            "doc_type": template.doc_type,
            "jurisdiction": template.jurisdiction,
            "similarity_tags": template.similarity_tags,
            "created_at": template.created_at.isoformat(),
            "variable_count": len(template.variables)
        })
    
    return result


@app.get("/api/templates/{template_id}")
def get_template(template_id: str, db: Session = Depends(get_db)):
    """
    Get a specific template by ID.
    """
    template = db.query(Template).filter(Template.template_id == template_id).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    variables = []
    for var in template.variables:
        variables.append({
            "key": var.key,
            "label": var.label,
            "description": var.description,
            "example": var.example,
            "required": var.required,
            "dtype": var.dtype,
            "regex": var.regex,
            "enum": var.enum
        })
    
    return {
        "template_id": template.template_id,
        "title": template.title,
        "file_description": template.file_description,
        "doc_type": template.doc_type,
        "jurisdiction": template.jurisdiction,
        "similarity_tags": template.similarity_tags,
        "body_md": template.body_md,
        "variables": variables,
        "created_at": template.created_at.isoformat()
    }


@app.post("/api/chat/match")
def match_template(
    query: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Find matching templates for a user query.
    """
    templates = db.query(Template).all()
    
    if not templates:
        return {
            "best_match": None,
            "alternatives": [],
            "message": "No templates available. Please upload a document first."
        }
    
    templates_data = []
    for t in templates:
        templates_data.append({
            "template_id": t.template_id,
            "title": t.title,
            "file_description": t.file_description,
            "doc_type": t.doc_type,
            "jurisdiction": t.jurisdiction,
            "similarity_tags": t.similarity_tags
        })
    
    match_result = gemini_service.find_matching_template(query, templates_data)
    
    best_match = match_result.get('best_match', {})
    
    if best_match.get('template_id') and best_match.get('confidence', 0) >= 0.6:
        template = db.query(Template).filter(
            Template.template_id == best_match['template_id']
        ).first()
        
        if template:
            return {
                "best_match": {
                    "template_id": template.template_id,
                    "title": template.title,
                    "confidence": best_match.get('confidence'),
                    "justification": best_match.get('justification'),
                    "doc_type": template.doc_type,
                    "jurisdiction": template.jurisdiction
                },
                "alternatives": match_result.get('alternatives', [])
            }
    
    return {
        "best_match": None,
        "alternatives": [],
        "message": "No suitable template found. Would you like to search the web for similar templates?"
    }


@app.post("/api/chat/questions")
def generate_questions(
    template_id: str = Form(...),
    user_query: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Generate questions for missing variables and prefill where possible.
    """
    template = db.query(Template).filter(Template.template_id == template_id).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    variables = []
    for var in template.variables:
        variables.append({
            "key": var.key,
            "label": var.label,
            "description": var.description,
            "example": var.example,
            "required": var.required,
            "dtype": var.dtype
        })
    
    # Try to prefill from user query
    prefilled = gemini_service.prefill_variables(user_query, variables)
    
    # Generate questions for remaining variables
    questions = gemini_service.generate_questions(variables, user_query)
    
    # Merge prefilled values with questions
    for q in questions:
        if q['key'] in prefilled:
            q['prefilled_value'] = prefilled[q['key']]
    
    return {
        "template_id": template_id,
        "questions": questions,
        "prefilled_count": len(prefilled)
    }


@app.post("/api/chat/generate")
def generate_draft(
    template_id: str = Form(...),
    user_query: str = Form(...),
    answers: str = Form(...),  # JSON string
    db: Session = Depends(get_db)
):
    """
    Generate a draft document from template and answers.
    """
    template = db.query(Template).filter(Template.template_id == template_id).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    try:
        answers_dict = json.loads(answers)
        
        # Replace variables in template
        draft = template.body_md
        for key, value in answers_dict.items():
            draft = draft.replace(f"{{{{{key}}}}}", str(value))
        
        # Save instance
        instance = Instance(
            template_id=template.id,
            user_query=user_query,
            answers_json=answers_dict,
            draft_md=draft
        )
        db.add(instance)
        db.commit()
        
        return {
            "instance_id": instance.id,
            "draft": draft,
            "template_title": template.title,
            "created_at": instance.created_at.isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search/web")
def search_web_templates(query: str = Form(...)):
    """
    Search the web for legal templates using Exa.ai (bonus feature).
    """
    if not settings.exa_api_key:
        raise HTTPException(
            status_code=503,
            detail="Web search feature not available. Please configure EXA_API_KEY."
        )
    
    results = exa_service.search_legal_templates(query)
    
    if not results:
        return {
            "results": [],
            "message": "No results found. Try refining your search query."
        }
    
    return {
        "results": results,
        "count": len(results)
    }


@app.post("/api/search/bootstrap")
async def bootstrap_from_web(
    result_index: int = Form(...),
    search_results: str = Form(...),  # JSON string
    db: Session = Depends(get_db)
):
    """
    Create a template from a web search result.
    """
    try:
        results = json.loads(search_results)
        
        if result_index >= len(results):
            raise HTTPException(status_code=400, detail="Invalid result index")
        
        selected = results[result_index]
        text = selected.get('text', '')
        
        if not text:
            raise HTTPException(status_code=400, detail="No text content available")
        
        # Process similar to document upload
        chunks = DocumentProcessor.chunk_text(text)
        all_variables = []
        metadata = {}
        
        for i, chunk in enumerate(chunks):
            extraction_result = gemini_service.extract_variables(
                chunk,
                previous_variables=all_variables if i > 0 else None
            )
            
            existing_keys = {v['key'] for v in all_variables}
            new_vars = [v for v in extraction_result.get('variables', []) if v['key'] not in existing_keys]
            all_variables.extend(new_vars)
            
            if i == 0:
                metadata = {
                    'similarity_tags': extraction_result.get('similarity_tags', []),
                    'doc_type': extraction_result.get('doc_type', 'unknown'),
                    'jurisdiction': extraction_result.get('jurisdiction', 'unknown'),
                    'file_description': extraction_result.get('file_description', '')
                }
        
        body_md = gemini_service.templatize_document(text, all_variables)
        
        return {
            "source": selected.get('title', 'Web Result'),
            "url": selected.get('url', ''),
            "variables": all_variables,
            "metadata": metadata,
            "preview": body_md[:500] + "..." if len(body_md) > 500 else body_md
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/instances")
def list_instances(db: Session = Depends(get_db)):
    """
    Get draft history.
    """
    instances = db.query(Instance).order_by(Instance.created_at.desc()).limit(50).all()
    
    result = []
    for instance in instances:
        result.append({
            "id": instance.id,
            "template_title": instance.template.title if instance.template else "Unknown",
            "user_query": instance.user_query,
            "created_at": instance.created_at.isoformat()
        })
    
    return result


def generate_yaml_template(template: Template, variables: List[dict]) -> str:
    """
    Generate YAML representation of a template.
    """
    front_matter = {
        'template_id': template.template_id,
        'title': template.title,
        'file_description': template.file_description,
        'jurisdiction': template.jurisdiction,
        'doc_type': template.doc_type,
        'variables': variables,
        'similarity_tags': template.similarity_tags
    }
    
    yaml_str = yaml.dump(front_matter, default_flow_style=False, allow_unicode=True)
    
    return f"---\n{yaml_str}---\n\n{template.body_md}"


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
