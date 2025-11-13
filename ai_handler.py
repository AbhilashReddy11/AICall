import os
import json
import openai
from typing import Tuple, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class AIHandler:
    def __init__(self):
        # Determine which model provider to use
        self.model_provider = os.getenv("MODEL_PROVIDER", "openai").lower()
        
        # Initialize the appropriate client
        if self.model_provider == "ollama":
            # Ollama runs locally, usually at http://localhost:11434
            ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
            self.client = openai.OpenAI(
                api_key="ollama",  # Ollama doesn't require a real API key
                base_url=ollama_base_url
            )
            self.model_name = os.getenv("OLLAMA_MODEL", "llama3.2")  # Default to llama3.2
            logger.info(f"Using Ollama model: {self.model_name} at {ollama_base_url}")
            
        elif self.model_provider == "local" or self.model_provider == "custom":
            # Any OpenAI-compatible local API (LM Studio, vLLM, etc.)
            local_base_url = os.getenv("LOCAL_API_BASE_URL", "http://localhost:1234/v1")
            local_api_key = os.getenv("LOCAL_API_KEY", "not-needed")
            self.client = openai.OpenAI(
                api_key=local_api_key,
                base_url=local_base_url
            )
            self.model_name = os.getenv("LOCAL_MODEL", "gpt-3.5-turbo")
            logger.info(f"Using local model: {self.model_name} at {local_base_url}")
            
        else:
            # Default: OpenAI
            self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model_name = "gpt-4" if os.getenv("USE_GPT4", "false").lower() == "true" else "gpt-3.5-turbo"
            logger.info(f"Using OpenAI model: {self.model_name}")
        
        # Language-specific messages
        self.language_messages = {
            "en-US": {
                "greeting": "Hello! Thank you for taking my call. I'm an AI assistant here to tell you about our product.",
                "ask_questions": "Do you have any questions about our product? Please feel free to ask.",
                "anything_else": "Is there anything else you'd like to know?",
                "goodbye": "Thank you for your time. Have a great day!",
                "transfer_message": "I apologize, but I'm having difficulty with that question. Let me connect you with my senior support team who can better assist you.",
                "transfer_fallback": "I apologize, but I'm unable to answer that question at the moment. Please contact our support team for assistance."
            },
            "es-ES": {
                "greeting": "¡Hola! Gracias por atender mi llamada. Soy un asistente de IA aquí para contarte sobre nuestro producto.",
                "ask_questions": "¿Tiene alguna pregunta sobre nuestro producto? Por favor, siéntase libre de preguntar.",
                "anything_else": "¿Hay algo más en lo que pueda ayudarle?",
                "goodbye": "Gracias por su tiempo. ¡Que tenga un gran día!",
                "transfer_message": "Lo siento, pero tengo dificultades con esa pregunta. Déjeme conectarle con nuestro equipo de soporte senior que puede ayudarle mejor.",
                "transfer_fallback": "Lo siento, pero no puedo responder esa pregunta en este momento. Por favor, contacte con nuestro equipo de soporte para obtener ayuda."
            },
            "fr-FR": {
                "greeting": "Bonjour! Merci d'avoir répondu à mon appel. Je suis un assistant IA ici pour vous parler de notre produit.",
                "ask_questions": "Avez-vous des questions sur notre produit? N'hésitez pas à demander.",
                "anything_else": "Y a-t-il autre chose que vous aimeriez savoir?",
                "goodbye": "Merci pour votre temps. Passez une excellente journée!",
                "transfer_message": "Je m'excuse, mais j'ai des difficultés avec cette question. Laissez-moi vous connecter avec notre équipe de support senior qui peut mieux vous aider.",
                "transfer_fallback": "Je m'excuse, mais je ne peux pas répondre à cette question pour le moment. Veuillez contacter notre équipe de support pour obtenir de l'aide."
            },
            "hi-IN": {
                "greeting": "नमस्ते! मेरी कॉल लेने के लिए धन्यवाद। मैं एक AI सहायक हूं जो आपको हमारे उत्पाद के बारे में बताने के लिए यहां हूं।",
                "ask_questions": "क्या आपके पास हमारे उत्पाद के बारे में कोई प्रश्न हैं? कृपया बेझिझक पूछें।",
                "anything_else": "क्या आप कुछ और जानना चाहेंगे?",
                "goodbye": "आपके समय के लिए धन्यवाद। आपका दिन शुभ हो!",
                "transfer_message": "मुझे खेद है, लेकिन मुझे उस प्रश्न में कठिनाई हो रही है। मुझे आपको हमारी वरिष्ठ सहायता टीम से जोड़ने दें जो आपकी बेहतर सहायता कर सकती है।",
                "transfer_fallback": "मुझे खेद है, लेकिन मैं उस प्रश्न का उत्तर इस समय नहीं दे सकता। कृपया सहायता के लिए हमारी सहायता टीम से संपर्क करें।"
            }
        }
        
        # Default to English if language not found
        self.default_language = "en-US"

    def get_language_messages(self, language: str) -> Dict[str, str]:
        """Get language-specific messages."""
        return self.language_messages.get(language, self.language_messages[self.default_language])

    def get_product_summary(self, product_info: dict, language: str = "en-US") -> str:
        """Get a concise summary of the product for initial greeting in the specified language."""
        if not product_info:
            messages = self.get_language_messages(language)
            return messages.get("greeting", "I'd like to tell you about our product.")
        
        # For now, return English summary. In production, you might want to translate
        # or have product info in multiple languages
        summary_parts = []
        
        if "product_name" in product_info:
            summary_parts.append(f"I'm calling about {product_info['product_name']}.")
        
        if "description" in product_info:
            summary_parts.append(product_info["description"])
        
        if "key_features" in product_info and isinstance(product_info["key_features"], list):
            features_text = "Some key features include: " + ", ".join(product_info["key_features"][:3])
            summary_parts.append(features_text)
        
        summary = " ".join(summary_parts) if summary_parts else "I'd like to tell you about our product."
        
        # If not English, ask AI to translate the summary
        if language != "en-US":
            try:
                translate_prompt = f"Translate the following product summary to {language}. Keep it natural and conversational. Only return the translation, nothing else:\n\n{summary}"
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": translate_prompt}],
                    temperature=0.3,
                    max_tokens=200
                )
                summary = response.choices[0].message.content.strip()
            except Exception as e:
                logger.error(f"Error translating summary: {str(e)}")
        
        return summary

    def handle_query(
        self, 
        user_query: str, 
        conversation_history: list = None,
        product_info: dict = None,
        language: str = "en-US"
    ) -> Tuple[str, bool]:
        """
        Handle a user query using OpenAI in the specified language.
        
        Args:
            user_query: The user's question
            conversation_history: Previous conversation messages
            product_info: Product information dictionary
            language: Language code (e.g., "en-US", "es-ES")
        
        Returns:
            Tuple[str, bool]: (AI response, should_transfer)
            should_transfer is True only in rare cases where AI cannot help
        """
        try:
            # System prompt designed to minimize transfers
            system_prompt = f"""You are a helpful AI assistant making a sales/product information call. 
You are speaking in {language}.
Your goal is to:
1. Provide clear, accurate information about the product
2. Answer customer questions to the best of your ability
3. Be friendly, professional, and conversational
4. Respond in {language}
5. Only suggest transferring to a senior/human support in EXTREME cases where:
   - You genuinely cannot provide any helpful information
   - The question requires access to systems you don't have
   - It's a complex technical issue beyond product information
   
IMPORTANT: You should try to answer questions creatively and helpfully. Only suggest transfer as a last resort (less than 1% of cases).
If you don't know something specific, try to provide general helpful information or ask clarifying questions.
Always respond in {language}."""
            
            # Build conversation context
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # Add product information
            if product_info:
                messages.append({
                    "role": "system", 
                    "content": f"Product Information: {json.dumps(product_info, indent=2, ensure_ascii=False)}"
                })
            
            # Add conversation history if available
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current user query
            messages.append({"role": "user", "content": user_query})
            
            # Get AI response using the configured client
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=300
                )
            except Exception as e:
                logger.error(f"Error calling {self.model_provider} API: {str(e)}")
                # Fallback message
                messages_dict = self.get_language_messages(language)
                return messages_dict.get("transfer_fallback", "I apologize, but I'm having a technical issue. Could you please rephrase your question?"), False
            
            ai_response = response.choices[0].message.content.strip()
            
            # Check if AI is suggesting transfer (very rare)
            # Look for keywords that indicate transfer is needed (in multiple languages)
            transfer_keywords = [
                "transfer you to", "transferir", "transférer", "स्थानांतरित",
                "connect you with my senior", "conectar con", "connecter avec", "वरिष्ठ से जोड़",
                "let me connect you", "déjame conectar", "laissez-moi vous connecter",
                "speak with a human", "hablar con un humano", "parler avec un humain",
                "contact support directly", "contactar soporte", "contacter le support"
            ]
            
            should_transfer = any(keyword.lower() in ai_response.lower() for keyword in transfer_keywords)
            
            # Additional check: if response is very short and unhelpful, might need transfer
            if len(ai_response) < 20 and ("don't know" in ai_response.lower() or "can't help" in ai_response.lower() or "no sé" in ai_response.lower() or "je ne sais pas" in ai_response.lower()):
                should_transfer = True
            
            logger.info(f"Query: {user_query[:50]}... | Language: {language} | Transfer: {should_transfer}")
            
            return ai_response, should_transfer
            
        except Exception as e:
            logger.error(f"Error in AI handler: {str(e)}")
            # On error, provide a helpful response in the specified language
            messages = self.get_language_messages(language)
            error_msg = messages.get("transfer_fallback", "I apologize, but I'm having a technical issue. Could you please rephrase your question?")
            return error_msg, False

