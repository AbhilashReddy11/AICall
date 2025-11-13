from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather
import json
import logging
from ai_handler import AIHandler
from call_manager import CallManager

load_dotenv()

app = FastAPI(title="AI Call System API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
twilio_client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)
ai_handler = AIHandler()
call_manager = CallManager(twilio_client, ai_handler)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Product info file path
PRODUCT_INFO_FILE = "product_info.json"


class CallResponse(BaseModel):
    success: bool
    message: str
    call_sids: Optional[List[str]] = None


@app.get("/")
async def root():
    return {"message": "AI Call System API", "status": "running"}


@app.post("/make-calls", response_model=CallResponse)
async def make_calls(
    numbers: str = Form(...),
    language: str = Form("en-US"),
    file: UploadFile = File(...)
):
    """
    Initiate calls to phone numbers with product information.
    
    Form Data:
    - numbers: Comma-separated phone numbers (e.g., "+1234567890,+0987654321")
    - language: Language code (e.g., "en-US", "es-ES", "fr-FR", "hi-IN")
    - file: JSON file containing product information
    """
    try:
        # Validate and parse phone numbers
        phone_numbers = [num.strip() for num in numbers.split(",") if num.strip()]
        if not phone_numbers:
            raise HTTPException(status_code=400, detail="At least one phone number is required")
        
        # Validate file format
        if not file.filename.endswith('.json'):
            raise HTTPException(status_code=400, detail="File must be a JSON file")
        
        # Read and parse product information
        content = await file.read()
        try:
            product_data = json.loads(content.decode('utf-8'))
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON format in file")
        
        # Validate language code (basic validation)
        valid_languages = ["en-US", "en-GB", "es-ES", "es-MX", "fr-FR", "de-DE", "it-IT", 
                          "pt-BR", "hi-IN", "ja-JP", "ko-KR", "zh-CN", "ar-SA"]
        if language not in valid_languages:
            logger.warning(f"Language {language} not in standard list, using anyway")
        
        # Validate Twilio configuration
        twilio_number = os.getenv("TWILIO_PHONE_NUMBER")
        if not twilio_number:
            raise HTTPException(status_code=500, detail="Twilio phone number not configured")
        
        # Get base URL for webhooks
        base_url = os.getenv("BASE_URL", "http://localhost:8000")
        
        call_sids = []
        
        for number in phone_numbers:
            try:
                # Store call context with product info and language
                call_context = {
                    "phone_number": number,
                    "language": language,
                    "product_info": product_data,
                    "transfer_count": 0
                }
                
                # Make the call
                call = twilio_client.calls.create(
                    to=number,
                    from_=twilio_number,
                    url=f"{base_url}/webhook/answer?language={language}",
                    method="POST"
                )
                
                call_manager.store_call_context(call.sid, call_context)
                call_sids.append(call.sid)
                logger.info(f"Call initiated to {number} in {language}, SID: {call.sid}")
                
            except Exception as e:
                logger.error(f"Failed to call {number}: {str(e)}")
                continue
        
        return CallResponse(
            success=True,
            message=f"Initiated {len(call_sids)} call(s) in {language}",
            call_sids=call_sids
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in make_calls: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))




@app.post("/webhook/answer")
async def handle_answer(
    CallSid: Optional[str] = Form(None),
    language: Optional[str] = Form("en-US")
):
    """
    Twilio webhook: Called when a call is answered.
    Returns TwiML to start the conversation in the specified language.
    """
    from fastapi.responses import Response
    
    response = VoiceResponse()
    
    # Get call context
    call_context = call_manager.get_call_context(CallSid or "")
    if not call_context:
        response.say("Error: Call context not found.", voice='alice', language='en-US')
        response.hangup()
        return Response(content=str(response), media_type='application/xml')
    
    # Get language and product info from context
    lang = call_context.get("language", language or "en-US")
    product_info = call_context.get("product_info", {})
    
    # Get language-specific messages
    messages = ai_handler.get_language_messages(lang)
    
    # Greet the customer
    response.say(messages["greeting"], voice='alice', language=lang)
    
    # Provide product information
    product_summary = ai_handler.get_product_summary(product_info, lang)
    response.say(product_summary, voice='alice', language=lang)
    
    # Ask if they have questions
    response.say(messages["ask_questions"], voice='alice', language=lang)
    
    # Gather user input
    gather = Gather(
        input='speech',
        action=f'/webhook/gather?language={lang}',
        method='POST',
        speech_timeout='auto',
        language=lang
    )
    response.append(gather)
    
    # Fallback if no input
    response.redirect(f'/webhook/gather?language={lang}', method='POST')
    
    return Response(content=str(response), media_type='application/xml')


@app.post("/webhook/gather")
async def handle_gather(
    CallSid: Optional[str] = Form(None),
    SpeechResult: Optional[str] = Form(None),
    From: Optional[str] = Form(None),
    language: Optional[str] = Form("en-US")
):
    """
    Twilio webhook: Handles user speech input and AI responses.
    """
    from fastapi.responses import Response
    
    response = VoiceResponse()
    
    # Get call context
    call_context = call_manager.get_call_context(CallSid or "")
    if not call_context:
        response.say("Error: Call context not found.", voice='alice', language='en-US')
        response.hangup()
        return Response(content=str(response), media_type='application/xml')
    
    # Get language and product info from context
    lang = call_context.get("language", language or "en-US")
    product_info = call_context.get("product_info", {})
    
    # Get conversation history for this call
    conversation_history = call_manager.get_conversation_history(CallSid or "")
    
    # Get user query from speech result
    user_query = SpeechResult or ""
    
    # Get language-specific messages
    messages = ai_handler.get_language_messages(lang)
    
    # If no speech result, check if they want to continue
    if not user_query or len(user_query.strip()) == 0:
        # Ask again
        response.say(messages["ask_questions"], voice='alice', language=lang)
        gather = Gather(
            input='speech',
            action=f'/webhook/gather?language={lang}',
            method='POST',
            speech_timeout='auto',
            language=lang
        )
        response.append(gather)
        response.say(messages["goodbye"], voice='alice', language=lang)
        response.hangup()
        return Response(content=str(response), media_type='application/xml')
    
    # Add user message to conversation history
    if CallSid:
        call_manager.add_to_conversation(CallSid, "user", user_query)
    
    # Get AI response with product info and language
    ai_response, should_transfer = ai_handler.handle_query(
        user_query, 
        conversation_history, 
        product_info, 
        lang
    )
    
    # Add AI response to conversation history
    if CallSid:
        call_manager.add_to_conversation(CallSid, "assistant", ai_response)
    
    if should_transfer:
        # Transfer to human support (rare case)
        support_number = os.getenv("SUPPORT_PHONE_NUMBER")
        if support_number:
            response.say(messages["transfer_message"], voice='alice', language=lang)
            response.dial(support_number)
        else:
            response.say(messages["transfer_fallback"], voice='alice', language=lang)
            response.hangup()
    else:
        response.say(ai_response, voice='alice', language=lang)
        response.say(messages["anything_else"], voice='alice', language=lang)
        
        # Continue gathering
        gather = Gather(
            input='speech',
            action=f'/webhook/gather?language={lang}',
            method='POST',
            speech_timeout='auto',
            language=lang
        )
        response.append(gather)
        
        # Timeout handling
        response.say(messages["goodbye"], voice='alice', language=lang)
        response.hangup()
    
    return Response(content=str(response), media_type='application/xml')


@app.post("/webhook/status")
async def handle_status(
    CallSid: Optional[str] = Form(None),
    CallStatus: Optional[str] = Form(None)
):
    """
    Twilio webhook: Called for call status updates.
    """
    # Log call status updates
    logger.info(f"Call {CallSid} status: {CallStatus}")
    
    # Clean up when call ends
    if CallStatus in ["completed", "failed", "busy", "no-answer", "canceled"]:
        if CallSid:
            call_manager.cleanup_call(CallSid)
    
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

