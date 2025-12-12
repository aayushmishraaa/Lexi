# Lexi - Legal Document Assistant

**Full-Stack AI-Powered Legal Document Templating & Drafting System**

Lexi is an intelligent document automation platform that converts legal documents into reusable templates, extracts variables using AI, and enables natural language document drafting through an interactive chat interface.

## 🌟 Features

### Core Features
- **📄 Document Ingestion**: Upload DOCX/PDF files and automatically convert them to templates
- **🤖 AI Variable Extraction**: Uses Google Gemini AI to identify and extract reusable variables
- **💬 Conversational Drafting**: Natural language chat interface for document generation
- **🎯 Smart Template Matching**: Automatically finds the best template for your request
- **❓ Intelligent Q&A**: Human-friendly questions for missing information (no raw variable names)
- **📝 Markdown Templates**: YAML front-matter + Markdown body format
- **🗂️ Template Management**: Browse, search, and manage your template library

### Bonus Features
- **🌐 Web Search Integration**: Uses Exa.ai to find similar templates online when no local match exists
- **🔄 Template Bootstrapping**: Automatically create templates from web search results
- **📊 Chunked Processing**: Handles long documents by processing in chunks with variable deduplication

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│                  (Next.js + TypeScript)                      │
│  ┌──────────┐  ┌───────────┐  ┌─────────────────────┐     │
│  │  Upload  │  │   Chat    │  │  Template Library   │     │
│  │  Section │  │  Section  │  │      Section        │     │
│  └──────────┘  └───────────┘  └─────────────────────┘     │
└────────────────────────┬────────────────────────────────────┘
                         │ REST API
┌────────────────────────┴────────────────────────────────────┐
│                        Backend                               │
│                   (FastAPI + Python)                         │
│  ┌───────────────┐  ┌──────────────┐  ┌─────────────┐     │
│  │   Document    │  │    Gemini    │  │     Exa     │     │
│  │   Processor   │  │   Service    │  │   Service   │     │
│  └───────────────┘  └──────────────┘  └─────────────┘     │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              SQLite/PostgreSQL Database               │  │
│  │  Templates • Variables • Documents • Instances        │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Google Gemini API Key** (free tier available at [Google AI Studio](https://makersuite.google.com/app/apikey))
- **Exa.ai API Key** (optional, $5 free credit at [exa.ai](https://exa.ai/))

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Lexi
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env and add your API keys:
# GEMINI_API_KEY=your_gemini_api_key_here
# EXA_API_KEY=your_exa_api_key_here (optional)

# Run the server
python main.py
```

The backend will start at `http://localhost:8000`

### 3. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will start at `http://localhost:3000`

### 4. Access the Application

Open your browser and navigate to `http://localhost:3000`

## 📖 Usage Guide

### Uploading a Document

1. Click on the **"Upload Document"** tab
2. Drag and drop a DOCX or PDF file (or click to browse)
3. Click **"Process Document"**
4. Review the detected variables and metadata
5. Edit the template title if needed
6. Click **"Save as Template"**

### Drafting a Document

1. Click on the **"Draft Document"** tab
2. Type your request, e.g., "Draft a notice to insurer in India"
3. Review the matched template
4. Click **"Use This Template"**
5. Answer the questions (some may be pre-filled)
6. Click **"Generate Draft"**
7. Copy, download, or regenerate the draft

### Using Web Search (Bonus Feature)

If no local template matches your request:
1. The system will offer to search the web
2. Click **"Search Web for Templates"**
3. Review the results from Exa.ai
4. Select a result to create a template
5. Continue with the drafting flow

## 🗄️ Database Schema

### Templates
- `id`: Primary key
- `template_id`: Unique identifier (e.g., tpl_notice_insurer_123)
- `title`: Human-readable title
- `file_description`: Description for matching
- `doc_type`: Category (legal_notice, contract, etc.)
- `jurisdiction`: e.g., IN, US, UK
- `similarity_tags`: Array of keywords for retrieval
- `body_md`: Markdown template with {{variables}}
- `created_at`: Timestamp

### Template Variables
- `id`: Primary key
- `template_id`: Foreign key to templates
- `key`: Variable name (snake_case)
- `label`: Human-friendly label
- `description`: Explanation
- `example`: Sample value
- `required`: Boolean
- `dtype`: Data type (string, date, number)
- `regex`: Optional validation pattern
- `enum`: Optional allowed values

### Documents
- `id`: Primary key
- `filename`: Original filename
- `mime`: MIME type
- `raw_text`: Extracted text
- `embedding`: Optional vector embedding
- `created_at`: Timestamp

### Instances
- `id`: Primary key
- `template_id`: Foreign key to templates
- `user_query`: Original user request
- `answers_json`: Variable values as JSON
- `draft_md`: Generated markdown
- `created_at`: Timestamp

## 🎯 Template Format

Templates are stored as Markdown with YAML front-matter:

```yaml
---
template_id: tpl_incident_notice_v1
title: Incident Notice to Insurer
file_description: Notice to insurance company regarding claim
jurisdiction: IN
doc_type: legal_notice
variables:
  - key: claimant_full_name
    label: Claimant's full name
    description: Person/entity raising the claim
    example: "Rajesh Kumar"
    required: true
  - key: incident_date
    label: Date of incident
    description: The date the insured event occurred (ISO 8601)
    example: "2025-07-12"
    required: true
  - key: policy_number
    label: Policy number
    description: Insurance policy reference
    example: "302786965"
    required: true
similarity_tags: ["insurance", "notice", "india", "motor", "health"]
---

Dear Sir/Madam,

On {{incident_date}}, {{claimant_full_name}} hereby notifies you under Policy {{policy_number}}...
```

## 🤖 AI Integration

### Gemini API Usage

The system uses Google's Gemini 1.5 Flash model for:

1. **Variable Extraction**: Identifies reusable fields in documents
2. **Template Generation**: Converts documents to templates with placeholders
3. **Template Matching**: Finds the best template for a user query
4. **Question Generation**: Creates human-friendly questions for variables
5. **Variable Pre-filling**: Extracts information from user queries

### Prompt Engineering Best Practices

The system implements:
- **Structured Prompts**: Clear system goals and instructions
- **JSON-only Responses**: Validates and parses AI responses
- **Context Preservation**: Passes previous variables for deduplication
- **Domain-specific Guidelines**: Legal document handling rules
- **Fallback Mechanisms**: Graceful error handling

### Smart Features

- **Chunked Processing**: Long documents are split into chunks, each processed with awareness of previously extracted variables
- **Variable Deduplication**: Ensures logically identical fields use the same key
- **Human-friendly Questions**: No raw variable names shown to users
- **Format Validation**: ISO dates, currency formats, regex patterns

## 🌐 Exa.ai Integration (Bonus)

When enabled, Exa.ai provides:
- Neural search for legal documents online
- Content extraction from search results
- Automatic template creation from web sources

## 🔧 Configuration

### Environment Variables

**Backend (.env)**
```env
GEMINI_API_KEY=your_gemini_api_key
EXA_API_KEY=your_exa_api_key  # Optional
DATABASE_URL=sqlite:///./lexi.db
MAX_FILE_SIZE_MB=10
ALLOWED_EXTENSIONS=.pdf,.docx
```

**Frontend**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📂 Project Structure

```
Lexi/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── database.py             # SQLAlchemy models
│   ├── gemini_service.py       # Gemini AI integration
│   ├── document_processor.py   # Document text extraction
│   ├── exa_service.py          # Exa.ai web search
│   ├── requirements.txt        # Python dependencies
│   └── .env.example            # Environment template
│
├── frontend/
│   ├── app/
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Main page
│   │   └── globals.css         # Global styles
│   ├── components/
│   │   ├── UploadSection.tsx   # Document upload UI
│   │   ├── ChatSection.tsx     # Chat interface
│   │   └── TemplatesList.tsx   # Template library
│   ├── lib/
│   │   └── api.ts              # API client
│   ├── package.json
│   └── tsconfig.json
│
├── samples/                    # Example legal documents
├── README.md
└── .gitignore
```

## 🧪 API Endpoints

### Document Management
- `POST /api/upload` - Upload and process document
- `POST /api/templates` - Save processed document as template
- `GET /api/templates` - List all templates
- `GET /api/templates/{template_id}` - Get specific template

### Chat & Drafting
- `POST /api/chat/match` - Match template to user query
- `POST /api/chat/questions` - Generate questions for variables
- `POST /api/chat/generate` - Generate draft from answers

### Web Search (Bonus)
- `POST /api/search/web` - Search web for templates
- `POST /api/search/bootstrap` - Create template from web result

### History
- `GET /api/instances` - Get draft history

## 🎨 Frontend Features

### Upload Section
- Drag & drop file upload
- File validation (type, size)
- Real-time variable detection
- Metadata review and editing
- Save/discard confirmation

### Chat Section
- Natural language input
- Template matching cards
- Question-answer flow
- Draft preview with Markdown rendering
- Copy and download options

### Templates Library
- Grid view of all templates
- Metadata display (doc type, jurisdiction, tags)
- Variable count
- Creation date

## 🔒 Security Considerations

- File type and size validation
- API key protection via environment variables
- Input sanitization
- CORS configuration
- Database injection prevention (SQLAlchemy ORM)

## 📈 Performance Optimizations

- Chunked document processing
- Variable deduplication
- Lazy loading of templates
- Database indexing on key fields
- Response pagination for large datasets

## 🐛 Troubleshooting

### Common Issues

**Backend won't start**
- Check if Python 3.10+ is installed: `python --version`
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Ensure `.env` file exists with valid API keys

**Frontend won't start**
- Check Node.js version: `node --version`
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Check port 3000 is available

**Document upload fails**
- Verify file format (DOCX or PDF only)
- Check file size (max 10MB by default)
- Ensure backend is running

**No templates found**
- Upload at least one document first
- Check database file exists: `lexi.db`

**Gemini API errors**
- Verify API key is correct in `.env`
- Check API quota at Google AI Studio
- Review error message for specific issues

## 📊 Sample Output

### Template File Example

See `samples/template_notice_insurer.md` for a complete template example.

### Variables Export (JSON)

```json
[
  {
    "key": "claimant_full_name",
    "label": "Claimant's full name",
    "description": "Person or entity raising the claim",
    "example": "Rajesh Kumar",
    "required": true,
    "dtype": "string"
  },
  {
    "key": "incident_date",
    "label": "Date of incident",
    "description": "The date the insured event occurred",
    "example": "2025-07-12",
    "required": true,
    "dtype": "date"
  }
]
```

## 🚢 Deployment

### Backend (Production)

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend (Production)

```bash
# Build for production
npm run build

# Start production server
npm run start
```

### Docker Support (Optional)

Create `Dockerfile` for containerized deployment.

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📝 License

This project is created as part of a take-home assessment.

## 👥 Team

Created by: [Your Name]
Date: December 2025

## 🙏 Acknowledgments

- Google Gemini AI for intelligent document processing
- Exa.ai for web search capabilities
- FastAPI and Next.js communities

## 📞 Support

For issues or questions:
- Open a GitHub issue
- Check the troubleshooting section
- Review API documentation

---

**Note**: This system is designed for legal document templating and should be reviewed by legal professionals before use in production. Always validate generated documents for accuracy and compliance.

**Tracking ID**: Created by UOIONHHC
