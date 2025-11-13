# Accounts Required for AI Call System

## Summary

You need **2 accounts** to run this system:

1. **Twilio Account** (for phone calls)
2. **OpenAI Account** (for AI conversations)

---

## 1. Twilio Account (Required)

**Sign up:** [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)

**What you'll get:**
- Account SID (starts with `AC...`)
- Auth Token
- Phone Number (need to purchase one)

**Where to find:**
- Dashboard: [https://console.twilio.com/](https://console.twilio.com/)
- Account SID & Auth Token: Main dashboard
- Phone Number: Phone Numbers > Manage > Buy a number

**Cost:**
- Free trial: $15.50 credit
- Voice calls: ~$0.013/minute
- Phone number: ~$1/month

---

## 2. OpenAI Account (Required)

**Sign up:** [https://platform.openai.com/](https://platform.openai.com/)

**What you'll get:**
- API Key (starts with `sk-...`)

**Where to find:**
- API Keys: [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- Click "Create new secret key"

**Cost:**
- Pay-as-you-go
- GPT-3.5-turbo: ~$0.002 per 1K tokens
- GPT-4: ~$0.03-0.06 per 1K tokens
- Average call: ~500-1000 tokens

**Important:** Add billing information to use the API

---

## .env File Template

Create a `.env` file in the project root:

```env
# Twilio (Required)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890

# OpenAI (Required)
OPENAI_API_KEY=sk-1234567890abcdef1234567890abcdef

# Optional
BASE_URL=http://localhost:8000
SUPPORT_PHONE_NUMBER=+1234567890
USE_GPT4=false
```

---

## Quick Setup Steps

1. ✅ Create Twilio account → Get Account SID, Auth Token, Phone Number
2. ✅ Create OpenAI account → Get API Key → Add billing
3. ✅ Create `.env` file with all credentials
4. ✅ Run: `uvicorn main:app --reload`

For detailed instructions, see [ENV_SETUP.md](ENV_SETUP.md)

