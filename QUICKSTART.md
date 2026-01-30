# 🚀 DeployFlow - Quick Start

## ✅ Statut du Serveur
Le backend fonctionne correctement sur **http://localhost:7860**

## 🎯 Pour Déployer une Application

### 1. Vérifiez que les serveurs tournent

**Backend** (Terminal 1):
```bash
cd backend
python app.py
```
Vous devriez voir: `✅ Toutes les clés API sont configurées correctement`

**Frontend** (Terminal 2):
```bash
cd frontend  
npm run dev
```
Accédez à: **http://localhost:5173**

### 2. Créez un compte ou connectez-vous

- Email: n'importe quel email
- Password: n'importe quel mot de passe

### 3. Déployez un projet

Sur le Dashboard:
1. Collez une URL GitHub (ex: `https://github.com/pallets/flask`)
2. Cliquez **"Deploy"**
3. Attendez les étapes:
   - **Testing...** (2 secondes)
   - **Deploying...** (traitement)
   - **Deployed!** (succès)

### 4. Accédez à votre app

Un popup affichera:
```
✅ Deployed Successfully | ✅ Tests detected | ✅ Tests simulated: PASSED | ✅ Security scan: OK

Access your app here:
https://demo-project-1.onrender.com
```

Le lien apparaît aussi sur la carte du projet (bouton **"View App"**).

## 🔑 Mode avec API Keys (Optionnel)

Pour un **vrai déploiement sur Render**:

1. Éditez `backend/.env`:
```env
RENDER_API_KEY=votre_clé_render
GEMINI_API_KEY=votre_clé_gemini
```

2. Redémarrez le backend

3. Les déploiements seront **réels** sur Render !

## 🤖 Chatbot

Cliquez sur le bouton flottant (Dashboard uniquement) pour poser des questions.

## ⚠️ Troubleshooting

**"Error connecting to server"**
- Vérifiez que le backend tourne sur port 7860
- Rafraîchissez la page frontend (Ctrl+R)
- Vérifiez la console browser (F12)

**Le déploiement échoue**
- Vérifiez que l'URL GitHub est publique
- Vérifiez que le repo contient un `requirements.txt`

## 🎉 C'est tout !

Votre plateforme est **100% fonctionnelle** !
