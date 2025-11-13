# AI Call System API

FastAPI-based backend for making AI-powered phone calls. The AI handles product information delivery and customer queries, with rare fallback to human support.

## Features

- 📞 Make outbound calls to multiple numbers via API
- 📁 Upload product information via JSON file
- 🤖 AI-powered conversation (OpenAI or FREE local models)
- 💰 Cost-effective: Support for Ollama, LM Studio, and other local models
- 🎤 Speech-to-text and text-to-speech via Twilio
- 🔄 Automatic call transfer to human support (rare cases only)
- ⚡ FastAPI with Uvicorn server

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Create `.env` file:**

   Copy the template file and rename it:
   ```bash
   # Windows
   copy env.template .env
   
   # Linux/Mac
   cp env.template .env
   ```

   Then edit `.env` and add your actual credentials:

```env
# Required: Twilio Account Credentials
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Required: OpenAI API Key
OPENAI_API_KEY=sk-your_openai_api_key

# Optional: Base URL for webhooks (use ngrok for local dev)
BASE_URL=http://localhost:8000

# Optional: Support phone number for call transfers
SUPPORT_PHONE_NUMBER=+1234567890

# Optional: Use GPT-4 instead of GPT-3.5-turbo (default: false)
USE_GPT4=false
```

### Where to Get Credentials:

#### **Twilio Account (Required)**
1. Sign up at [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)
2. Go to [Twilio Console Dashboard](https://console.twilio.com/)
3. **Account SID & Auth Token:**
   - Found on the main dashboard
   - Account SID: Starts with `AC...`
   - Auth Token: Click to reveal (starts with your auth token)
4. **Phone Number:**
   - Go to Phone Numbers > Manage > Buy a number
   - Purchase a number (free trial includes $15.50 credit)
   - Copy the number in E.164 format (e.g., `+1234567890`)

#### **AI Model Provider (Required)**

You can choose between **OpenAI (paid)** or **Local Models (FREE)**:

**Option 1: OpenAI (Paid)**
1. Sign up at [https://platform.openai.com/](https://platform.openai.com/)
2. Go to [API Keys section](https://platform.openai.com/api-keys)
3. Click "Create new secret key"
4. Copy the key (starts with `sk-...`)
5. **Note:** You'll need to add billing information to use the API
6. Set in `.env`: `MODEL_PROVIDER=openai`

**Option 2: Local Models (FREE - Recommended)**
- **Ollama** (easiest): Install from [https://ollama.ai/](https://ollama.ai/)
- **LM Studio**: Download from [https://lmstudio.ai/](https://lmstudio.ai/)
- See [LOCAL_MODELS_SETUP.md](LOCAL_MODELS_SETUP.md) for detailed setup
- Set in `.env`: `MODEL_PROVIDER=ollama` or `MODEL_PROVIDER=local`

#### **BASE_URL (Optional - Required for Production)**
- **Local Development:** Use [ngrok](https://ngrok.com/) to expose your local server
  ```bash
  ngrok http 8000
  # Copy the https URL (e.g., https://abc123.ngrok.io)
  ```
- **Production:** Use your domain URL (e.g., `https://api.yourdomain.com`)

#### **SUPPORT_PHONE_NUMBER (Optional)**
- Phone number where calls should be transferred when AI cannot help
- Can be any phone number (Twilio number or regular number)
- Only used in rare cases (<1% of calls)

3. **Run the server:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or:
```bash
python main.py
```

## API Endpoints

### Make Calls
**POST** `/make-calls`

Initiate calls to phone numbers with product information and language.

**Request:** Multipart form data with:
- `numbers`: Comma-separated phone numbers (e.g., `"+1234567890,+0987654321"`)
- `language`: Language code (e.g., `"en-US"`, `"es-ES"`, `"fr-FR"`, `"hi-IN"`) - Default: `"en-US"`
- `file`: JSON file containing product information

**Response:**
```json
{
  "success": true,
  "message": "Initiated 2 call(s) in en-US",
  "call_sids": ["CAxxxxx", "CAyyyyy"]
}
```

**Product Info JSON Format:**
```json
{
  "product_name": "Your Product Name",
  "description": "Detailed description...",
  "key_features": [
    "Feature 1",
    "Feature 2"
  ],
  "pricing": "Pricing information",
  "contact_info": "Contact details",
  "faq": {
    "Question 1?": "Answer 1",
    "Question 2?": "Answer 2"
  }
}
```

**Supported Languages:**
- `en-US` - English (US)
- `es-ES` - Spanish (Spain)
- `fr-FR` - French
- `hi-IN` - Hindi
- And more (Twilio supports many languages)

### 4. Webhooks (Twilio)
- **POST** `/webhook/answer` - Called when call is answered
- **POST** `/webhook/gather` - Handles user speech input
- **POST** `/webhook/status` - Call status updates

## How It Works

1. **Single API Call:** POST to `/make-calls` with phone numbers, language, and product info file
2. **Twilio Connection:** Twilio calls the numbers and hits `/webhook/answer`
3. **AI Greeting:** AI introduces itself in the specified language and provides product information
4. **Product Info:** AI tells the customer about the product using the uploaded file
5. **Questions:** AI asks if the customer has any questions
6. **Conversation:** AI handles customer queries in the specified language via `/webhook/gather`
7. **Rare Transfer:** Only transfers to human if AI genuinely cannot help (<1% cases)

## Local Development with ngrok

For local development, use ngrok to expose your server:

```bash
ngrok http 8000
```

Then update `BASE_URL` in `.env` with the ngrok URL.

## Configuration

- **Minimize Transfers:** The AI is configured to answer creatively and only transfer in extreme cases
- **Model Selection:** Set `USE_GPT4=true` in `.env` to use GPT-4 (more expensive but better)
- **Product Info:** Upload product info file with each call request via `/make-calls` endpoint

## Example Usage

```python
import requests

# Make calls with phone numbers, language, and product info file
with open("product_info.json", "rb") as f:
    response = requests.post(
        "http://localhost:8000/make-calls",
        data={
            "numbers": "+1234567890,+0987654321",
            "language": "en-US"
        },
        files={"file": ("product_info.json", f, "application/json")}
    )
print(response.json())
```

**Using curl:**
```bash
curl -X POST "http://localhost:8000/make-calls" \
  -F "numbers=+1234567890,+0987654321" \
  -F "language=es-ES" \
  -F "file=@product_info.json"
```
