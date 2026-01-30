import os
import requests
import google.generativeai as genai
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

RENDER_API_KEY = os.getenv('RENDER_API_KEY')
RENDER_OWNER_ID = os.getenv('RENDER_OWNER_ID')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

print("=== DIAGNOSTIC API DEPLOYFLOW ===")
print(f"Current Directory: {os.getcwd()}")

# 1. Test Render API
print("\n--- 1. TEST RENDER API ---")
if not RENDER_API_KEY:
    print("❌ RENDER_API_KEY manquant dans le fichier .env")
else:
    print(f"Clé trouvée: {RENDER_API_KEY[:5]}...{RENDER_API_KEY[-5:]}")
    
    headers = {
        'Authorization': f'Bearer {RENDER_API_KEY}',
        'Content-Type': 'application/json'
    }
    
    # Test 1.1: Vérifier l'accès utilisateur (User info)
    print("Test connexion Render...")
    try:
        response = requests.get('https://api.render.com/v1/owners', headers=headers)
        if response.status_code == 200:
            print("✅ Connexion Render réussie!")
            owners = response.json()
            print(f"Comptes trouvés: {len(owners)}")
            
            valid_owner = False
            for owner in owners:
                print(f" - Owner: {owner['owner']['name']} (ID: {owner['owner']['id']})")
                if owner['owner']['id'] == RENDER_OWNER_ID:
                    valid_owner = True
                    print("   ✅ Cet ID correspond à celui configuré dans RENDER_OWNER_ID")
            
            if not valid_owner:
                print(f"❌ ATTENTION: L'ID configuré '{RENDER_OWNER_ID}' ne correspond à aucun compte accessible par cette clé.")
        else:
            print(f"❌ Échec connexion Render: {response.status_code}")
            print(f"Réponse: {response.text}")
    except Exception as e:
        print(f"❌ Erreur lors de la requête Render: {e}")

# 2. Test Gemini API (Chatbot)
print("\n--- 2. TEST GEMINI API ---")
if not GEMINI_API_KEY:
    print("❌ GEMINI_API_KEY manquant dans le fichier .env")
else:
    print(f"Clé trouvée: {GEMINI_API_KEY[:5]}...{GEMINI_API_KEY[-5:]}")
    
    print("Test génération Gemini...")
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Dis juste 'OK' si tu me reçois.")
        
        if response and response.text:
            print(f"✅ Réponse Gemini reçue: {response.text}")
        else:
            print("❌ Pas de réponse texte de Gemini.")
    except Exception as e:
        print(f"❌ Erreur Gemini: {e}")

print("\n=== FIN DU DIAGNOSTIC ===")
