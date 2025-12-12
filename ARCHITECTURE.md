# Lexi Architecture & Prompt Design

## System Architecture Overview

### 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│                                                                   │
│  ┌────────────────┐  ┌────────────────┐  ┌─────────────────┐  │
│  │  Upload UI     │  │   Chat UI      │  │  Templates UI   │  │
│  │  - Drag/Drop   │  │  - Messages    │  │  - Grid View    │  │
│  │  - Validation  │  │  - Input       │  │  - Metadata     │  │
│  │  - Preview     │  │  - Actions     │  │  - Search       │  │
│  └────────────────┘  └────────────────┘  └─────────────────┘  │
│                                                                   │
│         Next.js 14 + TypeScript + TailwindCSS + React           │
└────────────────────────────┬──────────────────────────────────┘
                             │ HTTP/REST
┌────────────────────────────┴──────────────────────────────────┐
│                         API LAYER                               │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │               FastAPI REST Endpoints                     │  │
│  │  /api/upload  /api/templates  /api/chat/*  /api/search  │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                  │
│                      FastAPI + Python 3.10+                     │
└────────────────────────────┬──────────────────────────────────┘
                             │
┌────────────────────────────┴──────────────────────────────────┐
│                       SERVICE LAYER                             │
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────┐  │
│  │ Document         │  │ Gemini           │  │ Exa        │  │
│  │ Processor        │  │ Service          │  │ Service    │  │
│  │                  │  │                  │  │            │  │
│  │ - DOCX Extract   │  │ - Extract Vars   │  │ - Search   │  │
│  │ - PDF Extract    │  │ - Templatize     │  │ - Fetch    │  │
│  │ - Chunking       │  │ - Match          │  │ - Parse    │  │
│  │ - Validation     │  │ - Questions      │  │            │  │
│  │                  │  │ - Prefill        │  │            │  │
│  └──────────────────┘  └──────────────────┘  └────────────┘  │
│                                                                  │
└────────────────────────────┬──────────────────────────────────┘
                             │
┌────────────────────────────┴──────────────────────────────────┐
│                      DATA LAYER                                 │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │              SQLAlchemy ORM + SQLite/PostgreSQL           │ │
│  ├──────────────────────────────────────────────────────────┤ │
│  │  Templates  │  Variables  │  Documents  │  Instances     │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

### 2. Data Flow Diagrams

#### Flow A: Document Upload → Template Creation

```
User Upload
    │
    ├─→ File Validation (type, size)
    │
    ├─→ Text Extraction (DOCX/PDF → text)
    │
    ├─→ Chunking (split long docs)
    │
    ├─→ Gemini: Extract Variables
    │      ├─ Chunk 1 → Variables Set A
    │      ├─ Chunk 2 → Variables Set B (dedupe with A)
    │      └─ Chunk N → Variables Set N (dedupe with A+B+...)
    │
    ├─→ Gemini: Templatize Document
    │      └─ Replace values with {{variable}} placeholders
    │
    ├─→ User Review & Edit
    │
    └─→ Save to Database
           ├─ Template record
           └─ Variable records (foreign key)
```

#### Flow B: Chat → Draft Generation

```
User Query ("Draft a notice to insurer")
    │
    ├─→ Gemini: Match Template
    │      ├─ Analyze query intent
    │      ├─ Compare with all templates
    │      └─ Return best match + confidence
    │
    ├─→ If match found:
    │   │
    │   ├─→ Gemini: Prefill Variables
    │   │      └─ Extract info from query
    │   │
    │   ├─→ Gemini: Generate Questions
    │   │      └─ Human-friendly prompts
    │   │
    │   ├─→ User Answers Questions
    │   │
    │   ├─→ Replace Variables in Template
    │   │
    │   └─→ Return Draft
    │
    └─→ If no match:
        │
        ├─→ Offer Web Search (Exa.ai)
        │
        ├─→ User Selects Result
        │
        ├─→ Bootstrap: Create Template
        │
        └─→ Continue with drafting flow
```

## Prompt Design Documentation

### Core Principles

1. **Structured Instructions**: Clear, unambiguous requirements
2. **JSON-only Responses**: Enforce parseable output format
3. **Context Preservation**: Pass relevant state between prompts
4. **Fallback Handling**: Graceful degradation on errors
5. **Domain Expertise**: Legal document-specific guidelines

### Prompt 1: Variable Extraction

**Purpose**: Identify reusable fields in legal documents

**System Context**:
```
You are a legal document templating assistant. Your task is to identify 
reusable fields that should be variables in a template.
```

**Input Components**:
- Document text (raw or chunked)
- Previously discovered variables (for deduplication)

**Instructions**:
```
1. Return ONLY valid JSON, no markdown, no explanations
2. Deduplicate logically identical fields - use existing variable keys
3. Favor domain-generic, snake_case names (e.g., claimant_full_name)
4. For each variable provide: key, label, description, example, required, dtype
5. Extract metadata: similarity_tags, doc_type, jurisdiction
6. Do NOT variabilize statutory text or legal citations
7. Focus on party-specific facts: names, dates, amounts, addresses
```

**Output Schema**:
```json
{
  "variables": [
    {
      "key": "claimant_full_name",
      "label": "Claimant's full name",
      "description": "Person or entity raising the claim",
      "example": "Rajesh Kumar",
      "required": true,
      "dtype": "string",
      "regex": null,
      "enum": null
    }
  ],
  "similarity_tags": ["insurance", "notice", "india"],
  "doc_type": "legal_notice",
  "jurisdiction": "IN",
  "file_description": "Brief description"
}
```

**Key Features**:
- Chunked processing with deduplication
- Domain-specific field naming
- Metadata extraction for retrieval
- Type safety (dtype, regex, enum)

### Prompt 2: Document Templatization

**Purpose**: Convert document to template by replacing values with placeholders

**System Context**:
```
You are a document templating system. Convert documents into templates 
by replacing variable values with placeholders.
```

**Input Components**:
- Original document text
- List of variables with examples

**Instructions**:
```
1. Replace each variable's value with {{variable_key}}
2. Preserve all other text exactly, including formatting
3. Use double curly braces: {{key}} not {key}
4. Return ONLY the templatized text, no JSON, no explanations
5. Do NOT add YAML front-matter, just the body
```

**Example**:
```
Input: "Rajesh Kumar hereby notifies..."
Variable: {"key": "claimant_full_name", "example": "Rajesh Kumar"}
Output: "{{claimant_full_name}} hereby notifies..."
```

### Prompt 3: Template Matching

**Purpose**: Find the best template for a user query

**System Context**:
```
You are a legal template matching assistant. Find the best template 
for a user's request.
```

**Input Components**:
- User query (natural language)
- List of available templates with metadata

**Instructions**:
```
1. Return ONLY valid JSON
2. Analyze user request and find best match
3. Return template_id with confidence score (0.0 to 1.0)
4. Include brief justification (1-2 sentences)
5. If confidence < 0.6, set template_id to null
6. Also return 2-3 alternative template_ids
```

**Output Schema**:
```json
{
  "best_match": {
    "template_id": "tpl_xxx",
    "confidence": 0.85,
    "justification": "This template matches because..."
  },
  "alternatives": ["tpl_yyy", "tpl_zzz"]
}
```

### Prompt 4: Question Generation

**Purpose**: Create human-friendly questions for missing variables

**System Context**:
```
You are a conversational assistant helping draft legal documents.
Generate clear, polite questions for each variable.
```

**Input Components**:
- List of variables
- User context (original query)

**Instructions**:
```
1. Return ONLY valid JSON array
2. For each variable, create a human-friendly question
   (NOT "what is policy_number?")
3. Include format hints (e.g., "YYYY-MM-DD for dates")
4. Be professional but conversational
5. Order questions logically
```

**Example**:
```json
[
  {
    "key": "policy_number",
    "question": "What is the insurance policy number exactly as it appears on the policy schedule?",
    "hint": "Usually 8-12 digits"
  }
]
```

**Anti-patterns**:
- ❌ "policy_number?"
- ❌ "Enter policy_number"
- ❌ "What is the value for policy_number variable?"

**Good patterns**:
- ✅ "What is the insurance policy number on your policy schedule?"
- ✅ "Please provide the claim amount in Indian Rupees (numbers only)"
- ✅ "When did the incident occur? (Please use YYYY-MM-DD format)"

### Prompt 5: Variable Prefilling

**Purpose**: Extract values from user query to reduce questions

**System Context**:
```
You are extracting information from a user request to prefill 
template variables.
```

**Input Components**:
- User query
- List of variables that need values

**Instructions**:
```
1. Return ONLY valid JSON object
2. Extract information from query that matches variables
3. Return mapping of variable key to extracted value
4. Only include variables with confident extraction
5. Use proper formats (ISO dates, etc.)
```

**Example**:
```
Query: "Draft notice to National Insurance for motor accident on July 12, 2025"

Output:
{
  "insurer_name": "National Insurance",
  "policy_type": "Motor Vehicle",
  "incident_date": "2025-07-12"
}
```

## Advanced Techniques

### 1. Chunked Processing

For long documents (>8000 tokens):

```python
chunks = split_document(text, chunk_size=8000)
all_variables = []

for i, chunk in enumerate(chunks):
    # Pass previous variables for deduplication
    result = gemini.extract_variables(
        chunk, 
        previous_variables=all_variables if i > 0 else None
    )
    
    # Merge new variables (avoid duplicates)
    existing_keys = {v['key'] for v in all_variables}
    new_vars = [v for v in result['variables'] 
                if v['key'] not in existing_keys]
    all_variables.extend(new_vars)
```

**Benefits**:
- Handles arbitrarily long documents
- Maintains variable consistency
- Reduces token usage

### 2. Deduplication Strategy

**Problem**: Same field appears multiple times or in different chunks

**Solution**:
1. Use semantic field names (not doc-specific)
2. Pass previously discovered variables to AI
3. Instruct AI to reuse existing keys
4. Post-process: merge logically identical fields

**Example**:
```
Chunk 1 discovers: "claimant_full_name"
Chunk 2 sees: "Name of claimant: Rajesh Kumar"
→ AI reuses "claimant_full_name" (not creating "name_of_claimant")
```

### 3. Error Handling

All Gemini calls include:
```python
try:
    response = model.generate_content(prompt)
    result = clean_and_parse_json(response.text)
except json.JSONDecodeError:
    # Fallback to basic extraction
    return default_response()
except Exception as e:
    log_error(e)
    return error_response()
```

### 4. Response Cleaning

Gemini sometimes returns:
```
```json
{"key": "value"}
```
```

Cleaning:
```python
result = re.sub(r'^```json\s*', '', result)
result = re.sub(r'^```\s*', '', result)
result = re.sub(r'\s*```$', '', result)
json.loads(result)
```

## Performance Optimizations

### 1. Prompt Token Reduction

- Use concise instructions
- Avoid redundant examples
- Chunk large documents
- Cache frequent queries

### 2. Response Time

- Async API calls where possible
- Database connection pooling
- Index frequently queried fields
- Lazy load template bodies

### 3. Cost Management

- Use Gemini 1.5 Flash (cheaper than Pro)
- Implement request caching
- Batch similar operations
- Rate limit API calls

## Testing Prompts

### Unit Tests

```python
def test_variable_extraction():
    text = "Policy No. 123456 for John Doe"
    result = gemini.extract_variables(text)
    assert 'policy_number' in [v['key'] for v in result['variables']]
    assert 'claimant_full_name' in [v['key'] for v in result['variables']]
```

### Integration Tests

```python
def test_full_draft_flow():
    # Upload document
    template_id = upload_and_save(sample_doc)
    
    # Match template
    match = match_template("Draft notice to insurer")
    assert match['best_match']['template_id'] == template_id
    
    # Generate draft
    answers = {"policy_number": "123456", ...}
    draft = generate_draft(template_id, "test query", answers)
    assert "{{" not in draft  # All variables filled
```

## Monitoring & Debugging

### Key Metrics

- Extraction accuracy (% of correct variables detected)
- Template match confidence (avg score)
- Question quality (user feedback)
- Draft generation success rate
- API response times
- Token usage per request

### Debug Logging

```python
logger.info(f"Extracting variables from {len(text)} chars")
logger.debug(f"Prompt: {prompt[:100]}...")
logger.info(f"Extracted {len(variables)} variables")
logger.warning(f"Low confidence match: {confidence}")
```

## Future Improvements

1. **Vector Embeddings**: Use embeddings for better template matching
2. **Fine-tuning**: Train custom model on legal documents
3. **Multi-language**: Support documents in multiple languages
4. **Collaborative Editing**: Real-time template editing
5. **Version Control**: Track template changes over time
6. **Analytics Dashboard**: Visualize usage patterns

---

**Document Version**: 1.0  
**Last Updated**: December 2025  
**Tracking**: UOIONHHC
