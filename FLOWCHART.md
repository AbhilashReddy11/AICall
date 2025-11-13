# AI Call System - Flowchart & Architecture

## System Architecture Overview

```
┌─────────────┐
│   Your UI   │
│  (Frontend) │
└──────┬──────┘
       │
       │ POST /make-calls
       │ (numbers, language, file)
       ▼
┌─────────────────────────────────────────────────┐
│         FastAPI Server (main.py)                │
│  - Receives API request                         │
│  - Validates input                              │
│  - Stores product info & language per call      │
│  - Initiates Twilio calls                       │
└──────┬──────────────────────────────────────────┘
       │
       │ Twilio API Call
       ▼
┌─────────────────────────────────────────────────┐
│              Twilio Platform                     │
│  - Makes outbound phone calls                    │
│  - Handles speech-to-text                       │
│  - Handles text-to-speech                       │
│  - Manages call state                           │
└──────┬──────────────────────────────────────────┘
       │
       │ Webhooks (TwiML)
       ▼
┌─────────────────────────────────────────────────┐
│         FastAPI Webhook Handlers                 │
│  - /webhook/answer (call answered)              │
│  - /webhook/gather (user speech)                │
│  - /webhook/status (call status)                │
└──────┬──────────────────────────────────────────┘
       │
       │ AI Query
       ▼
┌─────────────────────────────────────────────────┐
│         OpenAI GPT (ai_handler.py)               │
│  - Processes user queries                       │
│  - Uses product info from file                  │
│  - Responds in specified language               │
│  - Decides if transfer needed                   │
└─────────────────────────────────────────────────┘
```

## Detailed Call Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         STEP 1: API Request                            │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ POST /make-calls
                              │ {
                              │   numbers: "+1234567890,+0987654321",
                              │   language: "en-US",
                              │   file: product_info.json
                              │ }
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    FastAPI Server Processing                            │
│  • Validates phone numbers                                             │
│  • Parses product info JSON file                                        │
│  • Validates language code                                              │
│  • Creates call context for each number                                 │
│  • Stores: {phone_number, language, product_info}                      │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ For each phone number
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    Twilio API: Initiate Call                            │
│  • twilio_client.calls.create()                                         │
│  • Sets webhook URL: /webhook/answer                                    │
│  • Returns Call SID                                                      │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ Call connects
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    STEP 2: Call Answered                                │
│                    POST /webhook/answer                                 │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ Retrieve call context
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    AI Handler: Get Product Summary                      │
│  • Loads product_info from call context                                │
│  • Gets language-specific greeting                                      │
│  • Translates product summary to target language                        │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ Generate TwiML
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    Twilio: Play Audio                                   │
│  1. "Hello! Thank you for taking my call..." (in language)             │
│  2. Product information (translated to language)                        │
│  3. "Do you have any questions?" (in language)                         │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ Gather speech input
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    STEP 3: User Speaks                                  │
│                    POST /webhook/gather                                 │
│                    SpeechResult: "What is the price?"                   │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ Extract user query
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    AI Handler: Process Query                            │
│  Input:                                                                  │
│  • User query: "What is the price?"                                     │
│  • Conversation history: []                                             │
│  • Product info: {pricing: "$99/month", ...}                            │
│  • Language: "en-US"                                                     │
│                                                                          │
│  Process:                                                                │
│  1. Build system prompt with language context                           │
│  2. Add product information to context                                  │
│  3. Add conversation history                                            │
│  4. Send to OpenAI GPT                                                  │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ OpenAI API Call
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    OpenAI GPT Processing                                │
│  Role:                                                                   │
│  • Understands user question                                            │
│  • Searches product_info for relevant data                              │
│  • Generates natural response in target language                         │
│  • Follows instructions to minimize transfers                          │
│                                                                          │
│  Response: "Our pricing starts at $99 per month..."                    │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              │ Check if transfer needed
                              ▼
                    ┌─────────┴─────────┐
                    │                   │
            Transfer? NO          Transfer? YES
                    │                   │
                    ▼                   ▼
┌───────────────────────────┐  ┌───────────────────────────┐
│  Continue Conversation   │  │  Transfer to Human       │
│  • Say AI response       │  │  • Say transfer message  │
│  • Ask "Anything else?"  │  │  • Dial support number   │
│  • Gather next input     │  │  • End call               │
└───────────────────────────┘  └───────────────────────────┘
                    │
                    │ User asks another question
                    ▼
         ┌──────────────────────┐
         │  Loop back to       │
         │  STEP 3: Gather     │
         │  (with history)     │
         └──────────────────────┘
                    │
                    │ User says "No" or timeout
                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    STEP 4: End Call                                     │
│                    POST /webhook/status                                 │
│                    CallStatus: "completed"                              │
│                                                                          │
│  • Clean up call context                                                │
│  • Remove conversation history                                           │
│  • Log call completion                                                   │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Roles

### 1. FastAPI Server (`main.py`)
**Role:** API Gateway & Request Handler

**Responsibilities:**
- ✅ Receives API requests from your UI
- ✅ Validates phone numbers, language, and product info file
- ✅ Stores call context (product info, language) per call
- ✅ Initiates calls via Twilio API
- ✅ Handles Twilio webhooks (answer, gather, status)
- ✅ Manages conversation state per call
- ✅ Routes queries to AI handler
- ✅ Generates TwiML responses for Twilio

**Key Functions:**
- `make_calls()` - Entry point for API requests
- `handle_answer()` - When call is answered
- `handle_gather()` - When user speaks
- `handle_status()` - Call status updates

---

### 2. Twilio Platform
**Role:** Telephony & Speech Processing

**Responsibilities:**
- ✅ Makes outbound phone calls
- ✅ Converts speech to text (Speech-to-Text)
- ✅ Converts text to speech (Text-to-Speech)
- ✅ Manages call state and routing
- ✅ Handles call events (answered, completed, etc.)
- ✅ Provides webhook infrastructure

**Key Features:**
- Speech recognition in multiple languages
- Natural-sounding TTS voices
- Call quality and reliability
- Global phone number coverage

---

### 3. AI Handler (`ai_handler.py`)
**Role:** Conversation Intelligence

**Responsibilities:**
- ✅ Processes user queries intelligently
- ✅ Uses product information to answer questions
- ✅ Responds in the specified language
- ✅ Maintains conversation context
- ✅ Decides when to transfer (rare cases)
- ✅ Translates product summaries

**Key Functions:**
- `get_product_summary()` - Creates product intro
- `handle_query()` - Processes user questions
- `get_language_messages()` - Language-specific prompts

**AI Behavior:**
- Tries to answer creatively
- Uses product info from uploaded file
- Only transfers in extreme cases (<1%)
- Maintains friendly, professional tone

---

### 4. OpenAI GPT
**Role:** Natural Language Understanding & Generation

**Responsibilities:**
- ✅ Understands user questions in any language
- ✅ Extracts relevant information from product data
- ✅ Generates natural, conversational responses
- ✅ Follows instructions to minimize transfers
- ✅ Adapts to conversation context

**Model Used:**
- Default: GPT-3.5-turbo (fast, cost-effective)
- Optional: GPT-4 (better quality, more expensive)

**Input:**
- System prompt with product info
- Conversation history
- User's current question
- Language specification

**Output:**
- Natural language response in target language
- Based on product information
- Contextually appropriate

---

### 5. Call Manager (`call_manager.py`)
**Role:** State Management

**Responsibilities:**
- ✅ Stores call context per Call SID
- ✅ Maintains conversation history
- ✅ Tracks transfer attempts
- ✅ Cleans up after call ends

**Data Stored:**
```python
{
  "phone_number": "+1234567890",
  "language": "en-US",
  "product_info": {...},
  "transfer_count": 0
}
```

---

## Decision Points

### When Does Transfer Happen?

```
User Query
    │
    ▼
┌─────────────────────┐
│  AI Processes Query  │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │            │
    ▼            ▼
Can Answer?  Cannot Answer?
    │            │
    │            ▼
    │    ┌──────────────────┐
    │    │ Check Keywords:  │
    │    │ - "transfer"     │
    │    │ - "connect"      │
    │    │ - "human"        │
    │    └────────┬─────────┘
    │             │
    │             ▼
    │    ┌──────────────────┐
    │    │ Very Short &     │
    │    │ Unhelpful?       │
    │    └────────┬─────────┘
    │             │
    │             ▼
    │    ┌──────────────────┐
    │    │ Transfer = YES  │
    │    │ (< 1% of cases) │
    │    └──────────────────┘
    │
    ▼
┌──────────────────┐
│ Transfer = NO    │
│ (99%+ of cases)  │
└──────────────────┘
```

## Language Flow

```
Product Info (JSON)
    │
    │ Language: "es-ES"
    ▼
┌─────────────────────┐
│  AI Handler         │
│  • Reads product    │
│  • Translates to    │
│    Spanish          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Twilio TTS         │
│  • Speaks in        │
│    Spanish          │
│  • Recognizes       │
│    Spanish speech   │
└─────────────────────┘
           │
           ▼
┌─────────────────────┐
│  OpenAI GPT         │
│  • Responds in      │
│    Spanish          │
│  • Uses Spanish     │
│    prompts          │
└─────────────────────┘
```

## Error Handling

```
Error Occurs
    │
    ├─ Twilio API Error
    │  └─> Log error, continue with next number
    │
    ├─ OpenAI API Error
    │  └─> Return helpful message, don't transfer
    │
    ├─ Invalid Product Info
    │  └─> Return 400 error to API caller
    │
    └─ Call Context Missing
       └─> Say error message, hang up
```

## Summary

**Your UI** → Sends phone numbers, language, product file
**FastAPI** → Validates, stores context, initiates calls
**Twilio** → Makes calls, handles speech
**AI Handler** → Processes queries intelligently
**OpenAI GPT** → Generates natural responses
**FastAPI** → Returns TwiML to Twilio
**Twilio** → Speaks to customer
**Loop** → Continues until call ends or transfer needed

The system is designed to handle the entire conversation autonomously, with human transfer as a rare fallback (<1% of cases).

