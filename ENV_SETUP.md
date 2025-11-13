# Environment Variables Setup Guide

This document explains all the environment variables required for the AI Call System.

## Required Variables

### 1. Twilio Account Credentials

**TWILIO_ACCOUNT_SID**
- **Where to get it:** [Twilio Console Dashboard](https://console.twilio.com/)
- **Format:** Starts with `AC` (e.g., `ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)
- **Steps:**
  1. Sign up at [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)
  2. Log in to [Console](https://console.twilio.com/)
  3. Your Account SID is displayed on the dashboard homepage

**TWILIO_AUTH_TOKEN**
- **Where to get it:** [Twilio Console Dashboard](https://console.twilio.com/)
- **Format:** Long alphanumeric string
- **Steps:**
  1. In Twilio Console, find "Auth Token" on the dashboard
  2. Click the eye icon to reveal it
  3. Copy the token (keep it secret!)

**TWILIO_PHONE_NUMBER**
- **Where to get it:** Twilio Console > Phone Numbers
- **Format:** E.164 format (e.g., `+1234567890`)
- **Steps:**
  1. Go to Phone Numbers > Manage > Buy a number
  2. Select your country and area
  3. Purchase a number (free trial includes $15.50 credit)
  4. Copy the number in E.164 format

### 2. OpenAI API Key

**OPENAI_API_KEY**
- **Where to get it:** [OpenAI Platform](https://platform.openai.com/api-keys)
- **Format:** Starts with `sk-` (e.g., `sk-1234567890abcdef...`)
- **Steps:**
  1. Sign up at [https://platform.openai.com/](https://platform.openai.com/)
  2. Go to API Keys section
  3. Click "Create new secret key"
  4. Give it a name (e.g., "AI Call System")
  5. Copy the key immediately (you won't see it again!)
  6. **Important:** Add billing information to use the API

## Optional Variables

### BASE_URL
- **Purpose:** Public URL where Twilio can reach your webhooks
- **Local Development:**
  - Use [ngrok](https://ngrok.com/): `ngrok http 8000`
  - Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
- **Production:**
  - Use your domain (e.g., `https://api.yourdomain.com`)
- **Default:** `http://localhost:8000` (only works with ngrok)

### SUPPORT_PHONE_NUMBER
- **Purpose:** Phone number for call transfers when AI cannot help
- **Format:** E.164 format (e.g., `+1234567890`)
- **When used:** Only in rare cases (<1% of calls) when AI genuinely cannot answer
- **Can be:** Any phone number (Twilio number or regular number)

### USE_GPT4
- **Purpose:** Choose between GPT-4 and GPT-3.5-turbo
- **Values:** `true` or `false` (default: `false`)
- **GPT-4:** Better quality, more expensive
- **GPT-3.5-turbo:** Faster, cheaper, good quality

## Example .env File

```env
# Twilio (Required)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890

# OpenAI (Required)
OPENAI_API_KEY=sk-1234567890abcdef1234567890abcdef

# Optional
BASE_URL=https://abc123.ngrok.io
SUPPORT_PHONE_NUMBER=+1234567890
USE_GPT4=false
```

## Quick Setup Checklist

- [ ] Create Twilio account
- [ ] Get Twilio Account SID
- [ ] Get Twilio Auth Token
- [ ] Purchase Twilio phone number
- [ ] Create OpenAI account
- [ ] Get OpenAI API key
- [ ] Add billing to OpenAI account
- [ ] Set up ngrok (for local dev) or domain (for production)
- [ ] Create `.env` file with all credentials
- [ ] Test the API

## Cost Estimates

**Twilio:**
- Free trial: $15.50 credit
- Voice calls: ~$0.013 per minute (varies by country)
- Phone number: ~$1/month

**OpenAI:**
- GPT-3.5-turbo: ~$0.002 per 1K tokens
- GPT-4: ~$0.03 per 1K tokens (input), ~$0.06 per 1K tokens (output)
- Average call: ~500-1000 tokens

## Security Notes

- **Never commit `.env` file to git** (it's in `.gitignore`)
- Keep your API keys secret
- Rotate keys if compromised
- Use environment variables in production (not `.env` files)

