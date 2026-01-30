# Bonnes Pratiques pour l'Intégration API Render

## 1. Sécurité des Clés API et Owner ID

### Création d'une API Key Dédiée
Ne jamais utiliser votre clé API personnelle principale pour des projets automatisés.
*   **Pratique:** Créez une clé spécifique nommée `DeployFlow_Project` dans le Dashboard Render.
*   **Avantage:** Si la clé est compromise, vous pouvez la révoquer sans affecter vos autres projets.

### Identification du Propriétaire (Owner ID)
L'API Render nécessite explicitement l'`ownerId` pour créer des services afin de savoir à qui facturer/attribuer la ressource.
*   **Récupération:** Utilisez le script de vérification fourni ou l'endpoint `/owners`.
*   **Configuration:** Stockez-le toujours dans le fichier `.env`, jamais en dur dans le code.

## 2. Gestion des Déploiements

### Validation des Pré-requis
Avant d'appeler l'API Render, vérifiez que le dépôt GitHub :
*   Est public (ou que Render a les droits d'accès).
*   Contient les fichiers de configuration nécessaires (`requirements.txt` pour Python, `package.json` pour Node).
*   Passe les tests locaux.

### Gestion des Erreurs et Timeouts
Les appels API peuvent échouer (réseau, quotas).
*   **Logs:** Enregistrez toujours la réponse complète de l'API (Status Code + Body) pour le débogage.
*   **Retry:** Si l'erreur est temporaire (5xx), implémentez une logique de réessai exponentiel.

## 3. Optimisation des Coûts (Free Tier)

*   **Instance Types:** Spécifiez `instanceType: "free"` dans le payload pour éviter des coûts inattendus (si votre compte le permet).
*   **Auto-suspend:** Rappelez aux utilisateurs que les services gratuits s'endorment après 15 minutes d'inactivité.

## 4. Webhooks
Pour un état de déploiement en temps réel, n'utilisez pas le polling (vérification continue).
*   **Meilleure pratique:** Configurez une "Deploy Hook Url" ou utilisez les Webhooks Render pour que Render notifie votre backend quand un déploiement réussit ou échoue.

## 5. Résolution des problèmes "Not Found"
Si une URL de service retourne 404 juste après création :
*   C'est normal. Le DNS et le build prennent du temps (2-5 minutes).
*   **Action:** Affichez un état "Building..." dans l'UI plutôt que de laisser l'utilisateur cliquer immédiatement sur le lien.
