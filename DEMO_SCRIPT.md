# Demo Video Script for Lexi Assessment

## Video Duration: ≤6 minutes

## Scene 1: Introduction (30 seconds)

**[Screen: Landing page]**

"Hello! Welcome to Lexi - an AI-powered legal document templating and drafting system.

Today I'll demonstrate:
1. Uploading a legal document to create a template
2. Using the chat interface to draft a new document
3. Bonus: Web search for templates when none exist locally

Let's get started!"

## Scene 2: Upload Document → Create Template (2 minutes)

**[Screen: Upload tab]**

"First, I'll upload a legal document - an Incident Notice to Insurer.

I'll drag and drop this PDF file... 

[Upload sample_notice_insurer.pdf]

The system is now processing the document using Google Gemini AI to:
- Extract clean text
- Identify reusable variables
- Generate metadata for retrieval

Great! The system has detected 12 variables. Let's review them:

[Scroll through variables]

- claimant_full_name
- policy_number  
- incident_date
- insurer_name
- demand_amount_inr
...and more

Each variable has:
- A human-friendly label
- A clear description
- An example extracted from the document
- Required/optional flag

The metadata shows this is:
- Document type: legal_notice
- Jurisdiction: India
- Tags: insurance, notice, claim, incident

I'll give it a title: 'Incident Notice to Insurer'

[Click Save as Template]

Perfect! Template saved successfully with ID: tpl_incident_notice_v1"

## Scene 3: Chat → Draft Document (2.5 minutes)

**[Screen: Draft Document tab]**

"Now let's use the chat interface to draft a new notice.

I'll type: 'Draft a notice to insurer for motor vehicle accident'

[Send message]

The system is analyzing my request...

Excellent! It found a matching template with 85% confidence.

[Show template match card]

The justification says: 'This template matches your request for an insurance claim notice, specifically designed for incident notifications.'

[Click 'Use This Template']

Now the system is:
1. Pre-filling variables it can extract from my query (like 'motor vehicle' for policy type)
2. Generating human-friendly questions for the remaining fields

Look at these questions - they're not asking 'what is claimant_full_name?' 

Instead, they ask:
- 'What is the insurance policy number exactly as it appears on the policy schedule?'
- 'Please provide the claim amount in Indian Rupees'
- 'When did the incident occur? Please use YYYY-MM-DD format'

Much more user-friendly! Some values are already pre-filled.

[Fill in answers]

Let me fill in the information:
- Claimant: Rajesh Kumar
- Policy number: 302786965
- Incident date: 2025-07-12
- Insurer: National Insurance Company
- Amount: 450,000 INR
...and so on

[Click Generate Draft]

And there's our complete legal notice! 

[Scroll through generated document]

It includes:
- Proper formatting with sections
- All variables filled in correctly
- Legal references (Insurance Act, IRDAI regulations)
- Professional language
- Contact information section

I can now:
- Copy to clipboard
- Download as Markdown
- Download as DOCX (coming soon)

[Click Copy]

Perfect!"

## Scene 4: Web Search Bonus Feature (45 seconds)

**[Screen: Chat interface]**

"Now let me demonstrate the bonus feature.

I'll ask for something we don't have: 'Draft a rental agreement for Victoria, Australia'

[Send message]

No local template found! But the system offers to search the web using Exa.ai.

[Click 'Search Web for Templates']

It's searching...

Great! Found 3 relevant templates from the web:
1. Residential Rental Agreement Template - Victoria
2. Lease Agreement Sample - Australian Format
3. Tenancy Agreement Guide

[Show results]

In a full implementation, I could select one of these results and the system would:
1. Fetch the full content
2. Process it like an uploaded document
3. Create a template automatically
4. Continue with the drafting flow

This demonstrates how the system can bootstrap new templates from the web when local templates don't match."

## Scene 5: Template Library (30 seconds)

**[Screen: Templates tab]**

"Finally, let's view our template library.

[Show templates grid]

Here we can see all saved templates with:
- Title and description
- Document type and jurisdiction
- Tags for easy discovery
- Number of variables
- Creation date

This makes it easy to browse and reuse templates."

## Scene 6: Conclusion (30 seconds)

**[Screen: Backend terminal showing logs]**

"Behind the scenes, the backend FastAPI server handles:
- Document processing
- Gemini AI integration
- Template matching
- Database storage

[Quick glimpse of code/architecture diagram]

Key technical highlights:
- Chunked processing for long documents
- Smart variable deduplication
- Template matching with confidence scores
- Human-friendly question generation
- Web search integration

Thank you for watching! All code, documentation, and sample templates are included in the repository."

---

## Recording Tips

1. **Preparation**:
   - Have backend running at localhost:8000
   - Have frontend running at localhost:3000
   - Prepare sample document ready to upload
   - Clear database or have clean state
   - Test full flow beforehand

2. **Screen Recording Settings**:
   - Use 1920x1080 resolution
   - Record at 30fps
   - Enable cursor highlighting
   - Include audio narration

3. **Editing**:
   - Add timestamps/chapters
   - Speed up slow parts (2x) with indicator
   - Add zoom/highlights for important UI elements
   - Include text overlays for key features

4. **Quality Checks**:
   - Audio is clear
   - Text is readable
   - No sensitive information visible
   - Demo flows smoothly
   - Under 6 minutes total

---

**Created for Lexi Assessment - UOIONHHC**
