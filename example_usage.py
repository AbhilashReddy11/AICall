"""
Example usage of the AI Call System API
"""
import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def make_calls_example():
    """Example of making calls with phone numbers, language, and product info file"""
    
    # Create product information
    product_info = {
        "product_name": "AI Assistant Pro",
        "description": "An advanced AI assistant that helps businesses automate customer interactions. Our solution provides 24/7 customer support, handles multiple languages, and integrates easily with your existing systems.",
        "key_features": [
            "24/7 availability",
            "Natural language understanding",
            "Multi-language support",
            "Easy integration",
            "Cost-effective solution"
        ],
        "pricing": "Starting at $99/month with a 14-day free trial",
        "contact_info": "Email: support@example.com, Phone: +1-800-123-4567",
        "faq": {
            "What is the setup time?": "Setup takes less than 5 minutes. We provide step-by-step guidance.",
            "Do you offer a free trial?": "Yes, we offer a 14-day free trial with full access to all features.",
            "What languages are supported?": "We support over 50 languages including English, Spanish, French, Hindi, and many more."
        }
    }
    
    # Save product info to file
    with open("example_product_info.json", "w", encoding='utf-8') as f:
        json.dump(product_info, f, indent=2, ensure_ascii=False)
    
    # Make calls with the file
    with open("example_product_info.json", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/make-calls",
            data={
                "numbers": "+1234567890,+0987654321",  # Comma-separated phone numbers
                "language": "en-US"  # Language code
            },
            files={"file": ("product_info.json", f, "application/json")}
        )
    
    print("Make Calls Response:", response.json())


def make_calls_spanish_example():
    """Example of making calls in Spanish"""
    product_info = {
        "product_name": "Asistente IA Pro",
        "description": "Un asistente de IA avanzado que ayuda a las empresas a automatizar las interacciones con los clientes.",
        "key_features": [
            "Disponibilidad 24/7",
            "Comprensión del lenguaje natural",
            "Soporte multiidioma"
        ],
        "pricing": "Desde $99/mes con prueba gratuita de 14 días"
    }
    
    with open("product_info_es.json", "w", encoding='utf-8') as f:
        json.dump(product_info, f, indent=2, ensure_ascii=False)
    
    with open("product_info_es.json", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/make-calls",
            data={
                "numbers": "+1234567890",
                "language": "es-ES"  # Spanish
            },
            files={"file": ("product_info.json", f, "application/json")}
        )
    
    print("Spanish Call Response:", response.json())


if __name__ == "__main__":
    # Uncomment to test:
    # make_calls_example()
    # make_calls_spanish_example()
    pass

