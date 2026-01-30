def get_bot_response(user_input):
    """
    Génère une réponse intelligente via Google Gemini
    Fallback sur des réponses simples si l'API n'est pas configurée
    """
    
    try:
        # Importer ici pour éviter les erreurs au démarrage
        from config import Config
        import google.generativeai as genai
        
        if Config.GEMINI_API_KEY:
            try:
                genai.configure(api_key=Config.GEMINI_API_KEY)
                # Utiliser le modèle flash qui est le standard actuel et gratuit
                model = genai.GenerativeModel('gemini-1.5-flash-latest')
                
                # Contexte système
                system_context = """Tu es un assistant expert pour DeployFlow.
                
TON RÔLE:
- Aider les développeurs à déployer sur Hugging Face Spaces via DeployFlow.
- Expliquer les erreurs Python courantes.
- Être bref, précis et encourageant.

SI ON TE POSE UNE QUESTION TECH:
- Donne une réponse directe.
- Ne dis pas "je ne sais pas" sauf si c'est hors sujet.

LANGUE: Français.
"""
                
                full_prompt = f"{system_context}\n\nUtilisateur: {user_input}\nAssistant:"
                
                response = model.generate_content(full_prompt)
                return response.text
                
            except Exception as e:
                print(f"Gemini API error: {e}")
                with open("chatbot_error.log", "a") as f:
                    f.write(f"Gemini Error: {e}\n")
                return get_fallback_response(user_input)
        
    except Exception as e:
        print(f"Chatbot error: {e}")
        with open("chatbot_error.log", "a") as f:
            f.write(f"General Error: {e}\n")
    
    # Fallback
    return get_fallback_response(user_input)

def get_fallback_response(user_input):
    """Réponses simples si Gemini n'est pas disponible"""
    user_input = user_input.lower()
    
    if "deploy" in user_input or "déploi" in user_input:
        return "Pour déployer, allez sur votre Dashboard, cliquez 'Deploy New Project', et collez l'URL GitHub de votre projet. Nous gérons le reste automatiquement !"
    
    elif "price" in user_input or "prix" in user_input or "gratuit" in user_input:
        return "DeployFlow utilise Render (gratuit) pour le déploiement. Vous pouvez déployer plusieurs applications sans frais !"
    
    elif "python" in user_input or "framework" in user_input:
        return "Nous supportons tous les frameworks Python : Flask, Django, FastAPI, et plus encore !"
    
    elif "test" in user_input:
        return "Avant chaque déploiement, nous exécutons automatiquement vos tests (pytest) et vérifions la sécurité de votre code."
    
    elif "error" in user_input or "erreur" in user_input or "problème" in user_input:
        return "Si votre déploiement échoue, vérifiez : 1) Votre requirements.txt est complet, 2) Votre code passe les tests, 3) Votre URL GitHub est correcte."
    
    elif "hello" in user_input or "bonjour" in user_input or "salut" in user_input:
        return "Bonjour ! Je suis votre assistant DeployFlow. Comment puis-je vous aider avec votre déploiement ?"
    
    else:
        return "Je suis là pour vous aider avec DeployFlow. Posez-moi des questions sur le déploiement, les tests, ou les frameworks supportés !"
