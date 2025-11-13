# System Roles & Responsibilities

## Quick Reference: Who Does What?

| Component | Role | Key Responsibility |
|-----------|------|-------------------|
| **Your UI** | Frontend | Sends API requests with phone numbers, language, and product file |
| **FastAPI** | API Server | Validates requests, manages call state, handles webhooks |
| **Twilio** | Telephony | Makes calls, converts speech↔text, manages call routing |
| **AI Handler** | Intelligence Layer | Processes queries, uses product info, decides responses |
| **OpenAI GPT** | Language Model | Understands questions, generates natural responses |
| **Call Manager** | State Keeper | Stores call context and conversation history |

---

## Detailed Role Breakdown

### 🖥️ Your UI / Frontend
**What it does:**
- User interface for your application
- Collects phone numbers from user
- Selects language preference
- Uploads product information file
- Makes API call to `/make-calls`

**Sends:**
```json
{
  "numbers": "+1234567890,+0987654321",
  "language": "en-US",
  "file": product_info.json
}
```

**Receives:**
```json
{
  "success": true,
  "message": "Initiated 2 call(s) in en-US",
  "call_sids": ["CAxxxxx", "CAyyyyy"]
}
```

---

### ⚡ FastAPI Server (`main.py`)
**What it does:**
- Receives and validates API requests
- Parses product information JSON
- Creates call context for each phone number
- Initiates calls via Twilio API
- Handles Twilio webhooks
- Routes queries to AI handler
- Generates TwiML responses

**Key Functions:**

1. **`make_calls()`**
   - Entry point for API requests
   - Validates input (numbers, language, file)
   - Stores product info and language per call
   - Initiates Twilio calls

2. **`handle_answer()`**
   - Called when customer answers phone
   - Retrieves call context (product info, language)
   - Gets product summary from AI handler
   - Generates greeting and product intro
   - Asks if customer has questions

3. **`handle_gather()`**
   - Called when customer speaks
   - Extracts speech-to-text result
   - Sends query to AI handler
   - Gets AI response
   - Decides: continue conversation or transfer
   - Generates next TwiML response

4. **`handle_status()`**
   - Called for call status updates
   - Cleans up when call ends
   - Logs call completion

**Data it manages:**
- Call contexts (product info, language per call)
- Conversation histories
- Call state

---

### 📞 Twilio Platform
**What it does:**
- Makes actual phone calls
- Converts customer's speech to text
- Converts AI's text to speech
- Manages call routing and state
- Provides webhook infrastructure

**Key Capabilities:**

1. **Outbound Calling**
   - Calls phone numbers globally
   - Handles call routing
   - Manages call quality

2. **Speech-to-Text (STT)**
   - Converts customer's voice to text
   - Supports multiple languages
   - Handles accents and variations

3. **Text-to-Speech (TTS)**
   - Converts AI responses to natural voice
   - Multiple voice options (Alice, etc.)
   - Supports many languages

4. **Webhooks**
   - Calls your server when events happen
   - Sends call data (CallSid, SpeechResult, etc.)
   - Receives TwiML instructions

**What it sends to your server:**
- Call answered → `/webhook/answer`
- Customer speaks → `/webhook/gather` (with SpeechResult)
- Call status changes → `/webhook/status`

**What it receives from your server:**
- TwiML XML instructions
- What to say
- When to gather input
- When to transfer

---

### 🤖 AI Handler (`ai_handler.py`)
**What it does:**
- Processes user queries intelligently
- Uses product information to answer questions
- Responds in the specified language
- Maintains conversation context
- Decides when transfer is needed (rare)

**Key Functions:**

1. **`get_product_summary()`**
   - Takes product info JSON
   - Creates concise summary
   - Translates to target language if needed
   - Returns formatted product introduction

2. **`handle_query()`**
   - Takes user's question
   - Builds context with product info
   - Sends to OpenAI GPT
   - Gets AI response
   - Checks if transfer needed
   - Returns response and transfer decision

3. **`get_language_messages()`**
   - Returns language-specific prompts
   - Greetings, questions, goodbyes
   - Transfer messages
   - Supports: en-US, es-ES, fr-FR, hi-IN, etc.

**AI Behavior:**
- ✅ Tries to answer creatively
- ✅ Uses product info from file
- ✅ Only transfers in extreme cases (<1%)
- ✅ Maintains friendly, professional tone
- ✅ Responds in target language

**Input:**
- User query
- Product information
- Conversation history
- Language code

**Output:**
- Natural language response
- Transfer decision (true/false)

---

### 🧠 OpenAI GPT
**What it does:**
- Understands natural language questions
- Extracts relevant info from product data
- Generates conversational responses
- Adapts to conversation context
- Responds in target language

**Model Used:**
- **Default:** GPT-3.5-turbo
  - Fast response time
  - Cost-effective (~$0.002 per 1K tokens)
  - Good quality for most use cases

- **Optional:** GPT-4
  - Better quality and understanding
  - More expensive (~$0.03-0.06 per 1K tokens)
  - Set `USE_GPT4=true` in .env

**What it receives:**
```
System Prompt:
"You are a helpful AI assistant making a sales call.
You are speaking in en-US.
Product Information: {product_info JSON}
Only transfer in extreme cases (<1%)."

Conversation History:
[
  {"role": "user", "content": "What is the price?"},
  {"role": "assistant", "content": "Our pricing starts at $99/month..."}
]

Current Query:
"What about a free trial?"
```

**What it generates:**
```
"Yes, we offer a 14-day free trial with full access 
to all features. You can sign up without a credit card."
```

**Key Abilities:**
- Natural language understanding
- Context awareness
- Multi-language support
- Creative problem-solving
- Follows instructions (minimize transfers)

---

### 📋 Call Manager (`call_manager.py`)
**What it does:**
- Stores call context per Call SID
- Maintains conversation history
- Tracks transfer attempts
- Cleans up after call ends

**Data Structure:**
```python
call_contexts = {
  "CA1234567890": {
    "phone_number": "+1234567890",
    "language": "en-US",
    "product_info": {
      "product_name": "...",
      "description": "...",
      ...
    },
    "transfer_count": 0
  }
}

conversation_histories = {
  "CA1234567890": [
    {"role": "user", "content": "What is the price?"},
    {"role": "assistant", "content": "Our pricing..."}
  ]
}
```

**Key Functions:**
- `store_call_context()` - Save call data
- `get_call_context()` - Retrieve call data
- `add_to_conversation()` - Add message to history
- `get_conversation_history()` - Get all messages
- `cleanup_call()` - Remove call data

---

## Data Flow Example

### Example: Customer asks "What is the price?"

```
1. Customer speaks: "What is the price?"
   ↓
2. Twilio STT converts to text: "What is the price?"
   ↓
3. Twilio sends to FastAPI: POST /webhook/gather
   {
     "CallSid": "CA123...",
     "SpeechResult": "What is the price?"
   }
   ↓
4. FastAPI extracts query
   ↓
5. FastAPI gets call context:
   {
     "language": "en-US",
     "product_info": {
       "pricing": "Starting at $99/month"
     }
   }
   ↓
6. FastAPI gets conversation history: []
   ↓
7. FastAPI calls AI Handler:
   ai_handler.handle_query(
     "What is the price?",
     [],
     product_info,
     "en-US"
   )
   ↓
8. AI Handler builds prompt for OpenAI:
   System: "You are an AI assistant... Product info: {pricing: $99/month}"
   User: "What is the price?"
   ↓
9. OpenAI GPT generates response:
   "Our pricing starts at $99 per month with a 14-day free trial."
   ↓
10. AI Handler checks: Should transfer? → NO
   ↓
11. FastAPI generates TwiML:
    <Say>Our pricing starts at $99 per month...</Say>
    <Say>Is there anything else you'd like to know?</Say>
    <Gather>...</Gather>
   ↓
12. Twilio TTS speaks to customer
   ↓
13. Customer hears response and can ask another question
```

---

## Transfer Decision Flow

```
User Query
    ↓
AI Handler processes
    ↓
OpenAI generates response
    ↓
AI Handler checks response:
    ├─ Contains transfer keywords? → Transfer
    ├─ Very short & unhelpful? → Transfer
    └─ Helpful response? → Continue
    ↓
If Transfer:
    → Say transfer message
    → Dial support number
    → End call
    
If Continue:
    → Say AI response
    → Ask "Anything else?"
    → Wait for next question
```

**Transfer Keywords (multiple languages):**
- "transfer you to"
- "connect you with my senior"
- "speak with a human"
- "contact support directly"
- (and equivalents in Spanish, French, Hindi, etc.)

**Transfer happens in <1% of cases because:**
- AI is instructed to be creative
- AI uses product info to answer
- AI asks clarifying questions
- AI provides general helpful info even if specific answer unknown

---

## Summary

**Your Role:**
- Provide phone numbers, language, product info
- Make API call

**FastAPI Role:**
- Orchestrate everything
- Manage state
- Route requests

**Twilio Role:**
- Handle telephony
- Speech processing
- Call management

**AI Handler Role:**
- Intelligent processing
- Context management
- Transfer decisions

**OpenAI Role:**
- Natural language understanding
- Response generation
- Multi-language support

**Result:**
- Automated AI calls
- Natural conversations
- Product information delivery
- Query answering
- Minimal human intervention needed

