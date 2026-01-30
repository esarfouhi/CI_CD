# Guide : Configuration Render pour Déploiement Réel

## 🎯 Objectif
Configurer DeployFlow pour déployer de **vraies applications** sur Render.

---

## 📋 Étape 1 : Créer un Compte Render

1. Allez sur **[render.com](https://render.com)**
2. Cliquez sur **"Get Started"**
3. Inscrivez-vous avec :
   - GitHub (recommandé)
   - OU Email

---

## 🔑 Étape 2 : Obtenir votre API Key

1. **Connectez-vous** à [dashboard.render.com](https://dashboard.render.com)

2. **Cliquez sur votre profil** (en haut à droite)

3. **Allez dans "Account Settings"**

4. **Dans le menu de gauche**, cliquez sur **"API Keys"**

5. **Cliquez sur "Create API Key"**
   - Name: `DeployFlow`
   - Cliquez **"Create API Key"**

6. **Copiez la clé** (elle commence par `rnd_...`)
   - ⚠️ **IMPORTANT** : Copiez-la immédiatement, elle ne sera plus visible !

---

## 💾 Étape 3 : Configurer DeployFlow

1. **Ouvrez** `backend/.env`

2. **Remplacez** la ligne `RENDER_API_KEY=...` par :
   ```env
   RENDER_API_KEY=rnd_votre_nouvelle_clé_ici
   ```

3. **Sauvegardez** le fichier

---

## 🔄 Étape 4 : Redémarrer le Backend

1. **Arrêtez** le serveur backend (Ctrl+C)

2. **Relancez** :
   ```bash
   cd backend
   python app.py
   ```

3. **Vérifiez** que vous voyez :
   ```
   ✅ Toutes les clés API sont configurées correctement
   ```

---

## 🚀 Étape 5 : Tester un Déploiement Réel

1. **Allez sur** http://localhost:5173

2. **Connectez-vous** à votre compte

3. **Déployez un projet simple** :
   - URL : `https://github.com/render-examples/flask-hello-world`
   - Cliquez **"Deploy"**

4. **Attendez** 2-5 minutes (premier déploiement Render)

5. **L'URL sera réelle** : `https://deployflow-project-X.onrender.com`

6. **Cliquez "View App"** → L'application sera **vraiment en ligne** ! 🎉

---

## ✅ Vérification

Pour vérifier que votre clé fonctionne :

```bash
cd backend
python -c "import requests; from config import Config; headers = {'Authorization': f'Bearer {Config.RENDER_API_KEY}'}; r = requests.get('https://api.render.com/v1/services', headers=headers); print(f'Status: {r.status_code}')"
```

**Résultat attendu** : `Status: 200`

---

## ⚠️ Limitations Render Free Tier

- **750 heures/mois** d'exécution gratuite
- **Services s'endorment** après 15 min d'inactivité
- **Premier accès lent** (réveil du service)
- **Parfait pour** : démos, projets personnels, tests

---

## 🎉 C'est tout !

Votre plateforme déploiera maintenant de **vraies applications** sur Render !
