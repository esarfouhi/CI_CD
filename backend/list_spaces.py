import os
from huggingface_hub import HfApi
from dotenv import load_dotenv

load_dotenv()
HF_TOKEN = os.getenv('HF_TOKEN')

print("=== DIAGNOSTIC HUGGING FACE SPACES ===")
print(f"Token utilisé : {HF_TOKEN[:5]}...")

api = HfApi(token=HF_TOKEN)

try:
    user = api.whoami()['name']
    print(f"✅ Utilisateur connecté : {user}")
    
    print("\n📦 Vos Spaces existants :")
    spaces = api.list_models(author=user) # Spaces sont listés comme des repos
    
    # Filter for Spaces specifically
    spaces = api.list_spaces(author=user)
    found = False
    for space in spaces:
        print(f" - https://huggingface.co/spaces/{space.id}")
        found = True
            
    if not found:
        print("❌ Aucun Space trouvé sur ce compte.")
        
except Exception as e:
    print(f"❌ Erreur : {e}")
