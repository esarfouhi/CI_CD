import os
import time
from huggingface_hub import HfApi
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv('HF_TOKEN')

print("=== DEBUG HUGGING FACE ===")
if not HF_TOKEN:
    print("❌ HF_TOKEN manquant ou vide!")
    exit(1)

print(f"Token trouvé: {HF_TOKEN[:5]}...")

api = HfApi(token=HF_TOKEN)

try:
    print("1. Vérification de l'identité...")
    user_info = api.whoami()
    user = user_info['name']
    print(f"✅ Connecté en tant que: {user}")
    
    print("\n2. Tentative de création de Space de test...")
    space_name = f"debug-space-{int(time.time())}"
    repo_id = f"{user}/{space_name}"
    
    print(f"Création de {repo_id}...")
    
    # Tentative de création
    url = api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        private=False
    )
    
    print(f"✅ Space créé avec succès: {url}")
    print(f"URL directe: https://huggingface.co/spaces/{repo_id}")
    
    print("\n3. Nettoyage (Suppression du Space de test)...")
    api.delete_repo(repo_id=repo_id, repo_type="space")
    print("✅ Space supprimé.")
    
except Exception as e:
    print(f"\n❌ ERREUR CRITIQUE: {e}")
    if "403" in str(e):
        print("💡 CONSEIL: Votre token n'a probablement pas les droits 'WRITE'.")
        print("   Allez sur https://huggingface.co/settings/tokens")
        print("   Créez un token de type 'WRITE' (pas 'READ').")

print("\n=== FIN DU TEST ===")
