# pipeline.py
# Version refactorée professionnelle — coller en remplacement du pipeline actuel
# (Contenu complet — identique à la version précédente que je t'ai fournie)
# --- Début du fichier ---
"""
Pipeline de Déploiement Universel - Version Professionnelle (refactor)
Principales améliorations :
 - Mode asynchrone configurable (PIPELINE_ASYNC=1 ou async_mode=True)
 - Statut / logs par projet (deployment_status.json)
 - Clone git robuste (timeout configurable, retries)
 - Résolution de module importable correcte (supporte sous-dossiers)
 - Scan des imports filtrant stdlib et modules locaux
 - Lecture du HF_TOKEN depuis env (fallback sur config.Config si présent)
 - Dockerfile généré en utilisant le module résolu
 - Gestion d'erreurs et logging améliorés
"""

import os
import subprocess
import shutil
import time
import ast
import re
import json
import threading
import sys
from pathlib import Path
from typing import Tuple, Optional, List

# Répertoire de déploiement (défaut : parent/deployments)
DEPLOYMENTS_DIR = os.path.join(os.path.dirname(os.getcwd()), 'deployments')
os.makedirs(DEPLOYMENTS_DIR, exist_ok=True)

# Configurables via env
DEFAULT_GIT_TIMEOUT = int(os.getenv("PIPELINE_GIT_TIMEOUT", "300"))  # secondes
GIT_RETRIES = int(os.getenv("PIPELINE_GIT_RETRIES", "2"))
ASYNC_DEFAULT = os.getenv("PIPELINE_ASYNC", "0") == "1"


class UniversalDeploymentPipeline:
    """Pipeline de déploiement universel pour applications Python"""

    # Configuration des frameworks supportés
    FRAMEWORKS = {
        'flask': {
            'patterns': ['Flask(', 'from flask import', 'import flask'],
            'files': ['app.py', 'main.py', 'application.py', 'server.py', 'run.py'],
            'default_object': 'app',
            'sdk': 'docker',
            'port': 7860
        },
        'fastapi': {
            'patterns': ['FastAPI(', 'from fastapi import', 'import fastapi'],
            'files': ['main.py', 'app.py', 'api.py', 'server.py'],
            'default_object': 'app',
            'sdk': 'docker',
            'port': 7860
        },
        'streamlit': {
            'patterns': ['import streamlit', 'streamlit.'],
            'files': ['app.py', 'streamlit_app.py', 'main.py'],
            'default_object': None,
            'sdk': 'streamlit',
            'port': 7860
        },
        'gradio': {
            'patterns': ['import gradio', 'gradio.Interface', 'gr.'],
            'files': ['app.py', 'demo.py', 'main.py'],
            'default_object': None,
            'sdk': 'gradio',
            'port': 7860
        },
        'django': {
            'patterns': ['django.', 'from django import'],
            'files': ['manage.py', 'wsgi.py', 'asgi.py'],
            'default_object': 'application',
            'sdk': 'docker',
            'port': 7860
        },
        'generic': {
            'patterns': [],
            'files': ['app.py', 'main.py'],
            'default_object': None,
            'sdk': 'docker',
            'port': 7860
        }
    }

    def __init__(self, github_url: str, project_id: int, project_name: str, hf_token: Optional[str] = None):
        self.github_url = github_url
        self.project_id = project_id
        self.project_name = project_name
        self.local_path: Optional[str] = None
        self.framework: Optional[str] = None
        self.entry_file: Optional[str] = None  # chemin relatif depuis local_path (ex: src/app/main.py)
        self._resolved_module: Optional[str] = None  # importable module (ex: src.app.main)
        self.app_object: Optional[str] = None
        self.hf_token = hf_token or os.environ.get("HF_TOKEN")
        self._status_file = None

    # ---- Logging & status helpers ----
    def _status_path(self) -> Path:
        return Path(self.local_path) / "deployment_status.json" if self.local_path else Path(DEPLOYMENTS_DIR) / f'project_{self.project_id}' / "deployment_status.json"

    def log(self, message: str, level: str = "INFO"):
        """Log des événements (stdout + deployment.log) et mettre à jour status file"""
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        log_msg = f"[{timestamp}] [{level}] {message}"
        print(log_msg)

        # Écrire dans deployment.log global du projet
        try:
            if self.local_path:
                log_path = Path(self.local_path) / "deployment.log"
            else:
                log_path = Path(DEPLOYMENTS_DIR) / "deployment.log"
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(log_msg + "\n")
        except Exception:
            pass

        # Mettre à jour status file (ajoute log au champ 'logs')
        try:
            status_path = self._status_path()
            status = {}
            if status_path.exists():
                try:
                    status = json.loads(status_path.read_text(encoding='utf-8'))
                except Exception:
                    status = {}
            status.setdefault("logs", []).append(log_msg)
            status.setdefault("updated_at", timestamp)
            status_path.parent.mkdir(parents=True, exist_ok=True)
            status_path.write_text(json.dumps(status, indent=2), encoding='utf-8')
        except Exception:
            pass

    def _write_status(self, state: str, message: Optional[str] = None, deploy_url: Optional[str] = None):
        """Écrire le statut courant du job dans deployment_status.json"""
        try:
            status_path = self._status_path()
            status_path.parent.mkdir(parents=True, exist_ok=True)
            status = {
                "project_id": self.project_id,
                "project_name": self.project_name,
                "state": state,
                "message": message or "",
                "deploy_url": deploy_url or "",
                "updated_at": time.strftime('%Y-%m-%d %H:%M:%S'),
                "logs": []
            }
            status_path.write_text(json.dumps(status, indent=2), encoding='utf-8')
        except Exception as e:
            self.log(f"Erreur écriture status: {e}", "ERROR")

    # ---- Public entrypoint ----
    def execute(self, async_mode: Optional[bool] = None) -> Tuple[bool, str, Optional[str]]:
        """
        Exécute le pipeline.
        Si async_mode True (ou PIPELINE_ASYNC=1), démarre en arrière-plan et retourne immédiatement.
        """
        # décider du mode asynchrone
        if async_mode is None:
            async_mode = ASYNC_DEFAULT

        # initialiser status path (même si local_path pas encore cloné)
        self._status_file = Path(DEPLOYMENTS_DIR) / f'project_{self.project_id}' / "deployment_status.json"
        self._write_status("Pending", "Pipeline scheduled")

        if async_mode:
            # Lancer en thread détaché
            thread = threading.Thread(target=self._run_and_update_status, daemon=True)
            thread.start()
            return True, "✅ Deployment scheduled (running in background)", None

        # mode synchrone : exécuter et renvoyer résultat final
        return self._run_and_update_status()

    def _run_and_update_status(self) -> Tuple[bool, str, Optional[str]]:
        """
        Exécution réelle du pipeline (séquentiel).
        Retourne (success, message, deploy_url)
        """
        self._write_status("Running", "Pipeline started")
        try:
            self.log(f"🚀 Démarrage du pipeline pour: {self.project_name}")

            # 1) Clone
            if not self._clone_repository():
                self._write_status("Failed", "Clone failed")
                return False, "❌ Échec du clone du repository", None

            # 2) Detect framework & entry
            if not self._detect_framework_and_entry():
                self._write_status("Failed", "Framework/entry detection failed")
                return False, "❌ Impossible de détecter le framework ou le point d'entrée", None

            # 3) Générer fichiers de déploiement
            if not self._generate_deployment_files():
                self._write_status("Failed", "Generation of deployment files failed")
                return False, "❌ Échec de la génération des fichiers de déploiement", None

            # 4) Déployer sur Hugging Face (si token dispo)
            deploy_url = self._deploy_to_huggingface()
            if not deploy_url:
                self._write_status("Failed", "Hugging Face deployment failed")
                return False, "❌ Échec du déploiement sur Hugging Face", None

            self._write_status("Deployed", "Deployment succeeded", deploy_url)
            self.log(f"✅ Déploiement réussi: {deploy_url}", "SUCCESS")
            return True, "✅ Application déployée avec succès", deploy_url

        except Exception as e:
            self.log(f"❌ Erreur critique: {str(e)}", "ERROR")
            import traceback
            traceback.print_exc()
            self._write_status("Failed", f"Erreur critique: {str(e)}")
            return False, f"❌ Erreur: {str(e)}", None

    # ---- Clonage Git robuste ----
    def _clone_repository(self) -> bool:
        """Clone le repository GitHub avec timeout configurable et retries"""
        try:
            self.local_path = os.path.join(DEPLOYMENTS_DIR, f'project_{self.project_id}')

            # Supprimer dossier existant (sauf si on veut garder pour debug)
            if os.path.exists(self.local_path):
                shutil.rmtree(self.local_path)

            self.log(f"📥 Clone de {self.github_url}")

            timeout = DEFAULT_GIT_TIMEOUT
            last_err = None
            for attempt in range(1, GIT_RETRIES + 1):
                try:
                    result = subprocess.run(
                        ['git', 'clone', '--depth', '1', self.github_url, self.local_path],
                        capture_output=True,
                        text=True,
                        timeout=timeout
                    )
                    if result.returncode == 0:
                        self.log("✅ Repository cloné avec succès")
                        return True
                    else:
                        last_err = result.stderr.strip() or result.stdout.strip()
                        self.log(f"Erreur git (attempt {attempt}): {last_err}", "WARNING")
                except subprocess.TimeoutExpired:
                    last_err = f"Timeout ({timeout}s) expired"
                    self.log(f"⏱️ Timeout du clone (tentative {attempt})", "WARNING")
                except Exception as e:
                    last_err = str(e)
                    self.log(f"Erreur clone (attempt {attempt}): {last_err}", "WARNING")
                # court délai avant retry
                time.sleep(2)

            self.log(f"Erreur git finale: {last_err}", "ERROR")
            return False

        except Exception as e:
            self.log(f"Erreur clone: {str(e)}", "ERROR")
            return False

    # ---- Détection framework & entrée ----
    def _detect_framework_and_entry(self) -> bool:
        """Détection intelligente du framework et du point d'entrée"""
        try:
            self.log("🔍 Détection du framework et point d'entrée...")

            python_files = list(Path(self.local_path).rglob('*.py'))
            if not python_files:
                self.log("Aucun fichier Python trouvé", "ERROR")
                return False

            # Score pour chaque framework
            framework_scores = {fw: 0 for fw in self.FRAMEWORKS.keys()}
            candidate_files = {fw: [] for fw in self.FRAMEWORKS.keys()}

            for py_file in python_files:
                try:
                    # Ignorer certains fichiers communs
                    if any(x in py_file.name.lower() for x in ['test', '__pycache__']):
                        continue
                    content = py_file.read_text(encoding='utf-8', errors='ignore')

                    for framework, config in self.FRAMEWORKS.items():
                        for pattern in config['patterns']:
                            if pattern in content:
                                framework_scores[framework] += 1
                                candidate_files[framework].append(py_file)
                except Exception:
                    continue

            # Choisir framework le mieux classé
            detected_framework = max(framework_scores, key=framework_scores.get)
            # N'accepter que si score > 0
            if framework_scores[detected_framework] == 0:
                # heuristiques par filename
                filenames = [p.name.lower() for p in python_files]
                guessed = None
                if 'manage.py' in filenames:
                    guessed = 'django'
                elif any('streamlit' in n for n in filenames):
                    guessed = 'streamlit'
                elif any('demo' in n or 'gradio' in n for n in filenames):
                    guessed = 'gradio'
                else:
                    guessed = 'generic'
                detected_framework = guessed

            self.framework = detected_framework
            config = self.FRAMEWORKS.get(self.framework, self.FRAMEWORKS['generic'])
            self.log(f"✅ Framework détecté: {self.framework} (score: {framework_scores.get(detected_framework,0)})")

            # Chercher le fichier d'entrée prioritairement dans candidates, sinon par noms standards récursifs
            entry_candidates = candidate_files.get(self.framework, []) or []
            if not entry_candidates:
                for filename in config.get('files', []):
                    matches = list(Path(self.local_path).rglob(filename))
                    if matches:
                        entry_candidates.extend(matches)
                        break

            # Si toujours rien, choisir premier .py utile
            if not entry_candidates:
                for py_file in python_files:
                    if py_file.name not in ['setup.py', 'config.py']:
                        entry_candidates.append(py_file)
                        break

            if not entry_candidates:
                self.log("Aucun point d'entrée trouvé", "ERROR")
                return False

            entry_file_path = entry_candidates[0]
            # chemin relatif -> module importable
            rel = os.path.relpath(entry_file_path, self.local_path)
            module_name = rel.replace(os.sep, ".")
            if module_name.endswith(".py"):
                module_name = module_name[:-3]
            # Enlever éventuels leading './'
            module_name = module_name.lstrip("./")
            self.entry_file = rel  # ex: src/app/main.py ou app.py
            self._resolved_module = module_name  # ex: src.app.main

            # Detect app object for flask/fastapi
            if self.framework in ['flask', 'fastapi']:
                self.app_object = self._detect_app_object(entry_file_path)
            else:
                self.app_object = config.get('default_object')

            self.log(f"✅ Point d'entrée: {self.entry_file}")
            if self.app_object:
                self.log(f"✅ Objet d'application: {self.app_object}")

            return True

        except Exception as e:
            self.log(f"Erreur détection: {str(e)}", "ERROR")
            return False

    def _detect_app_object(self, file_path: Path) -> str:
        """Détecte le nom de l'objet d'application (Flask/FastAPI)"""
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                    func_name = None
                    if isinstance(node.value.func, ast.Name):
                        func_name = node.value.func.id
                    elif isinstance(node.value.func, ast.Attribute):
                        func_name = node.value.func.attr
                    if func_name in ['Flask', 'FastAPI']:
                        if isinstance(node.targets[0], ast.Name):
                            return node.targets[0].id
            return 'app'
        except Exception:
            return 'app'

    # ---- Requirements / imports ----
    def _scan_imports(self) -> List[str]:
        """Scan des imports dans les fichiers Python (filtre stdlib & modules locaux)"""
        imports = set()
        try:
            stdlib = set()
            if hasattr(sys, "stdlib_module_names"):
                stdlib = set(sys.stdlib_module_names)
            else:
                # fallback minimal
                stdlib = {
                    'os', 'sys', 'json', 're', 'time', 'math', 'datetime', 'subprocess',
                    'pathlib', 'typing', 'logging', 'inspect', 'itertools'
                }
        except Exception:
            stdlib = set()

        for py_file in Path(self.local_path).rglob('*.py'):
            try:
                content = py_file.read_text(encoding='utf-8', errors='ignore')
                import_matches = re.findall(
                    r'^\s*(?:from\s+([A-Za-z0-9_\.]+)\s+import|import\s+([A-Za-z0-9_\.]+)(?:\s|$))',
                    content, re.MULTILINE
                )
                for match in import_matches:
                    module = match[0] or match[1]
                    base_module = module.split('.')[0]
                    if not base_module:
                        continue
                    if base_module in stdlib:
                        continue
                    # ignorer modules locaux (fichier .py ou package dir existant)
                    local_py = Path(self.local_path) / (base_module + '.py')
                    local_pkg = Path(self.local_path) / base_module
                    if local_py.exists() or local_pkg.exists():
                        continue
                    imports.add(base_module)
            except Exception:
                continue
        return list(imports)

    def _ensure_requirements(self):
        """Vérifie et complète requirements.txt de façon prudente (ajout en commentaire)"""
        req_path = Path(self.local_path) / 'requirements.txt'
        base_deps = {
            'flask': ['Flask', 'gunicorn'],
            'fastapi': ['fastapi', 'uvicorn[standard]'],
            'streamlit': ['streamlit'],
            'gradio': ['gradio'],
            'django': ['Django', 'gunicorn'],
            'generic': []
        }
        required = base_deps.get(self.framework, [])
        existing = ""
        if req_path.exists():
            existing = req_path.read_text(encoding='utf-8', errors='ignore')

        detected_imports = self._scan_imports()

        # On n'ajoute pas automatiquement, on documente / propose
        suggested = []
        for imp in sorted(set(required + detected_imports)):
            if imp.lower() not in existing.lower():
                suggested.append(imp)

        if suggested:
            # ajouter sous forme de commentaire en haut pour revue humaine
            comment_lines = ["# Suggested dependencies detected by pipeline (please review/pin versions):"]
            comment_lines += [f"# {dep}" for dep in suggested]
            content_to_add = "\n".join(comment_lines) + "\n"
            # Si requirements.txt existe, on l'augmente en tête (mais pas de modifications agressives)
            try:
                if req_path.exists():
                    old = req_path.read_text(encoding='utf-8', errors='ignore')
                    req_path.write_text(content_to_add + old, encoding='utf-8')
                else:
                    req_path.write_text(content_to_add, encoding='utf-8')
                self.log(f"✅ Requirements suggestions written ({len(suggested)} items). Please review requirements.txt")
            except Exception as e:
                self.log(f"Erreur écriture requirements: {e}", "WARNING")

    # ---- Génération Dockerfile / README ----
    def _generate_dockerfile(self):
        """Génère le Dockerfile adapté au framework en utilisant _resolved_module si possible"""
        module_name = getattr(self, '_resolved_module', None)
        if not module_name and self.entry_file:
            module_name = Path(self.entry_file).stem

        # Construire Dockerfile minimal selon framework
        if self.framework == 'flask':
            app_object = self.app_object or 'app'
            dockerfile = f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

EXPOSE 7860

CMD ["gunicorn", "-b", "0.0.0.0:7860", "-w", "2", "--timeout", "120", "{module_name}:{app_object}"]
"""
        elif self.framework == 'fastapi':
            app_object = self.app_object or 'app'
            dockerfile = f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

EXPOSE 7860

CMD ["uvicorn", "{module_name}:{app_object}", "--host", "0.0.0.0", "--port", "7860", "--workers", "2"]
"""
        elif self.framework == 'streamlit':
            dockerfile = f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

EXPOSE 7860

RUN mkdir -p ~/.streamlit && \\
    echo "[server]" > ~/.streamlit/config.toml && \\
    echo "headless = true" >> ~/.streamlit/config.toml && \\
    echo "port = 7860" >> ~/.streamlit/config.toml && \\
    echo "enableCORS = false" >> ~/.streamlit/config.toml

CMD ["streamlit", "run", "{self.entry_file}", "--server.port", "7860", "--server.address", "0.0.0.0"]
"""
        elif self.framework == 'gradio':
            dockerfile = f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

EXPOSE 7860

CMD ["python", "{self.entry_file}"]
"""
        elif self.framework == 'django':
            dockerfile = f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

RUN python manage.py collectstatic --noinput || true

EXPOSE 7860

CMD ["gunicorn", "--bind", "0.0.0.0:7860", "--timeout", "120", "wsgi:application"]
"""
        else:
            dockerfile = f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

EXPOSE 7860

CMD ["python", "{self.entry_file}"]
"""
        try:
            dockerfile_path = Path(self.local_path) / 'Dockerfile'
            dockerfile_path.write_text(dockerfile, encoding='utf-8')
            self.log("✅ Dockerfile généré")
        except Exception as e:
            self.log(f"Erreur écriture Dockerfile: {e}", "ERROR")

    def _generate_readme(self):
        """Génère README.md avec metadata"""
        sdk = self.FRAMEWORKS.get(self.framework, {}).get('sdk', 'docker')
        readme = f"""---
title: {self.project_name}
emoji: 🚀
colorFrom: blue
colorTo: purple
sdk: {sdk}
sdk_version: "3.10"
app_file: {self.entry_file or 'app.py'}
app_port: 7860
pinned: false
---

# {self.project_name}

Application déployée automatiquement via la Plateforme de Déploiement CI/CD.

**Source GitHub**: {self.github_url}

**Framework**: {self.framework.capitalize() if self.framework else "unknown"}

**Point d'entrée**: `{self.entry_file}`

---

Déployé avec ❤️ par [Deployment Platform](https://github.com/your-platform)
"""
        try:
            readme_path = Path(self.local_path) / 'README.md'
            readme_path.write_text(readme, encoding='utf-8')
            self.log("✅ README.md généré")
        except Exception as e:
            self.log(f"Erreur écriture README: {e}", "WARNING")

    def _generate_deployment_files(self) -> bool:
        """Coordonne la génération des fichiers nécessaires au déploiement"""
        try:
            self.log("📝 Génération des fichiers de déploiement...")
            self._ensure_requirements()
            self._generate_dockerfile()
            self._generate_readme()
            self.log("✅ Fichiers de déploiement générés")
            return True
        except Exception as e:
            self.log(f"Erreur génération: {str(e)}", "ERROR")
            return False

    # ---- Déploiement sur Hugging Face ----
    def _deploy_to_huggingface(self) -> Optional[str]:
        """Déploie sur Hugging Face Spaces"""
        try:
            # essayer de récupérer token : prioriser self.hf_token, puis env, puis config.Config.HF_TOKEN
            hf_token = self.hf_token or os.environ.get("HF_TOKEN")
            hf_username = None
            try:
                from config import Config as RepoConfig  # repo peut définir Config
                if not hf_token:
                    hf_token = getattr(RepoConfig, "HF_TOKEN", None)
                hf_username = getattr(RepoConfig, "HF_USERNAME", None)
            except Exception:
                pass

            if not hf_token:
                self.log("Token Hugging Face manquant. Exportez HF_TOKEN ou fournissez Config.HF_TOKEN", "ERROR")
                return None

            # Import local de huggingface_hub
            try:
                from huggingface_hub import HfApi, create_repo
            except Exception as e:
                self.log(f"huggingface_hub non installé: {e}", "ERROR")
                return None

            api = HfApi(token=hf_token)
            # récupérer username depuis whoami
            try:
                who = api.whoami()
                username = who.get("name") or who.get("user", {}).get("name") or hf_username or "demo"
            except Exception:
                username = hf_username or "demo"

            # créer nom safe pour le space
            clean_name = re.sub(r'[^a-zA-Z0-9-]', '-', self.project_name.lower())
            clean_name = re.sub(r'-+', '-', clean_name).strip('-')
            space_name = f"{clean_name}-{int(time.time() % 100000)}"
            repo_id = f"{username}/{space_name}"

            self.log(f"📦 Création du Space (ou vérification existant): {repo_id}")

            # create_repo via API (exist_ok safe)
            try:
                create_repo(repo_id=repo_id, repo_type="space", space_sdk=self.FRAMEWORKS.get(self.framework, {}).get('sdk', 'docker'), token=hf_token, exist_ok=True)
                self.log(f"✅ Space créé ou existant: {repo_id}")
            except TypeError:
                # fallback si create_repo signature diffère
                try:
                    api.create_repo(repo_id=repo_id, repo_type="space", exist_ok=True)
                    self.log(f"✅ Space créé via HfApi: {repo_id}")
                except Exception as e:
                    self.log(f"⚠️ Avertissement création repo: {e}", "WARNING")
            except Exception as e:
                self.log(f"⚠️ Avertissement création repo: {e}", "WARNING")

            # Upload des fichiers
            self.log("📤 Upload des fichiers...")
            try:
                api.upload_folder(folder_path=self.local_path, repo_id=repo_id, repo_type="space", token=hf_token)
                self.log("✅ Fichiers uploadés avec succès")
            except Exception as e:
                self.log(f"Erreur upload: {e}", "ERROR")
                return None

            space_url = f"https://huggingface.co/spaces/{repo_id}"
            self.log(f"🎉 Déploiement terminé: {space_url}", "SUCCESS")
            return space_url

        except Exception as e:
            self.log(f"Erreur déploiement HF: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            return None

    def _cleanup(self):
        """Nettoyage optionnel des fichiers temporaires"""
        try:
            if self.local_path and os.path.exists(self.local_path):
                # Par sécurité, on ne supprime pas automatiquement ; décommenter si nécessaire:
                # shutil.rmtree(self.local_path)
                pass
        except Exception:
            pass


# ---- Helper function public ----
def run_pipeline(github_url: str, project_id: int, project_name: str = "app", async_mode: Optional[bool] = None, hf_token: Optional[str] = None) -> Tuple[bool, str, Optional[str]]:
    """
    Point d'entrée principal du pipeline de déploiement

    Par défaut, si PIPELINE_ASYNC=1 dans les env, le pipeline est exécuté en arrière-plan.
    Tu peux forcer le mode en passant async_mode=True/False.
    """
    pipeline = UniversalDeploymentPipeline(github_url, project_id, project_name, hf_token=hf_token)
    return pipeline.execute(async_mode=async_mode)
