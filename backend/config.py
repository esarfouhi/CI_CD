import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
load_dotenv()

class Config:
    """Configuration centralisée pour DeployFlow"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    
    # Database
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API Keys
    HF_TOKEN = os.getenv('HF_TOKEN')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Gemini Configuration
    GEMINI_MODEL = 'gemini-1.5-flash'
    
    @staticmethod
    def validate():
        """Vérifie que les clés API nécessaires sont configurées"""
        missing = []
        
        if not Config.HF_TOKEN:
            missing.append('HF_TOKEN')
        
        if not Config.GEMINI_API_KEY:
            missing.append('GEMINI_API_KEY')
        
        if missing:
            print(f"⚠️  ATTENTION: Les clés API suivantes sont manquantes: {', '.join(missing)}")
            print(f"   Le système fonctionnera en mode simulation.")
            return False
        
        print("✅ Toutes les clés API sont configurées correctement")
        return True
