# 🔑 Guide : Obtenir l'Owner ID Render

## Étape 1 : Obtenir votre Owner ID

### Méthode 1 : Via PowerShell (Rapide)

Ouvrez PowerShell et tapez :

```powershell
$headers = @{
    "Authorization" = "Bearer rnd_mAPXV0eJphzFTPuZtIgPysalvb53"
}
$response = Invoke-RestMethod -Uri "https://api.render.com/v1/owners" -Headers $headers
$response | ConvertTo-Json
```

**Résultat attendu** :
```json
[
  {
    "id": "own-xxxxxxxxxxxxx",
    "name": "Votre Nom",
    "email": "votre@email.com"
  }
]
```

**Copiez l'ID** qui commence par `own-`

### Méthode 2 : Via le Dashboard Render

1. Allez sur [dashboard.render.com](https://dashboard.render.com)
2. Cliquez sur votre profil (en haut à droite)
3. L'URL de la page contient votre Owner ID :
   `https://dashboard.render.com/u/own-xxxxxxxxxxxxx`
4. Copiez la partie `own-xxxxxxxxxxxxx`

---

## Étape 2 : Configurer l'Owner ID

1. **Ouvrez** `backend/.env`

2. **Ajoutez** cette ligne :
   ```env
   RENDER_OWNER_ID=own-xxxxxxxxxxxxx
   ```

3. **Sauvegardez** le fichier

---

## Étape 3 : Mettre à jour le code

Le code sera automatiquement mis à jour pour utiliser l'Owner ID.

---

## Étape 4 : Redémarrer

```bash
cd backend
python app.py
```

---

## ✅ Vérification

Déployez un projet test :
- URL : `https://github.com/render-examples/flask-hello-world`
- Le déploiement créera un **vrai service** sur Render
- L'URL sera **réelle** et **fonctionnelle** ! 🎉

---

## 📊 Limites Render Free Tier

- **750 heures/mois** gratuites
- Services s'endorment après 15 min d'inactivité
- Réveil lent (10-30 secondes)
- **Parfait pour** : démos, projets personnels
