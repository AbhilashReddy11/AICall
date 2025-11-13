import logging
from typing import Dict, Optional
from twilio.rest import Client

logger = logging.getLogger(__name__)

class CallManager:
    """Manages call state and context."""
    
    def __init__(self, twilio_client: Client, ai_handler):
        self.twilio_client = twilio_client
        self.ai_handler = ai_handler
        self.call_contexts: Dict[str, dict] = {}
        self.conversation_histories: Dict[str, list] = {}
    
    def store_call_context(self, call_sid: str, context: dict):
        """Store context for a call."""
        self.call_contexts[call_sid] = context
        self.conversation_histories[call_sid] = []
        logger.info(f"Stored context for call {call_sid}")
    
    def get_call_context(self, call_sid: str) -> Optional[dict]:
        """Get context for a call."""
        return self.call_contexts.get(call_sid)
    
    def add_to_conversation(self, call_sid: str, role: str, content: str):
        """Add a message to conversation history."""
        if call_sid not in self.conversation_histories:
            self.conversation_histories[call_sid] = []
        
        self.conversation_histories[call_sid].append({
            "role": role,
            "content": content
        })
    
    def get_conversation_history(self, call_sid: str) -> list:
        """Get conversation history for a call."""
        return self.conversation_histories.get(call_sid, [])
    
    def increment_transfer_count(self, call_sid: str):
        """Increment transfer attempt count."""
        if call_sid in self.call_contexts:
            self.call_contexts[call_sid]["transfer_count"] = \
                self.call_contexts[call_sid].get("transfer_count", 0) + 1
    
    def cleanup_call(self, call_sid: str):
        """Clean up call data after call ends."""
        self.call_contexts.pop(call_sid, None)
        self.conversation_histories.pop(call_sid, None)
        logger.info(f"Cleaned up call {call_sid}")

