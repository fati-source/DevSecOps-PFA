# SecureFlow — Projet DevSecOps

## 1. Présentation du projet

SecureFlow est une application web développée dans le cadre d'un projet DevSecOps. Elle permet de centraliser les résultats des analyses de sécurité d'une application et de suivre leur évolution à travers un tableau de bord.

Le projet met en œuvre une démarche DevSecOps en intégrant des contrôles de sécurité tout au long du cycle de développement et de déploiement.

## 2. Objectifs

- Automatiser les tests et les contrôles de sécurité.
- Détecter les vulnérabilités dans le code et les dépendances.
- Analyser les images Docker et générer un SBOM.
- Vérifier la configuration de l'infrastructure.
- Tester l'application déployée.
- Centraliser les résultats des scans dans un tableau de bord.

## 3. Technologies et outils

| Technologie / Outil | Utilisation |
|---|---|
| Python / Flask | Développement de l'application web et de l'API |
| SQLite | Stockage de l'historique des scans |
| Docker | Conteneurisation |
| Docker Compose | Déploiement de l'environnement de staging |
| GitHub Actions | Automatisation du pipeline CI/CD |
| Pytest | Tests unitaires |
| Bandit | Analyse statique du code Python |
| pip-audit | Vérification des dépendances |
| Gitleaks | Détection des secrets |
| Trivy | Analyse des vulnérabilités des images |
| Syft | Génération du SBOM |
| Checkov | Analyse de sécurité du Dockerfile et de Terraform |
| OWASP ZAP | Tests de sécurité dynamique |
| Cosign | Signature et vérification de l'image Docker |
| Terraform | Gestion du volume Docker persistant |

## 4. Architecture du projet

L'application repose sur plusieurs composants :

- **Application Flask :** fournit le tableau de bord et l'API.
- **Base SQLite :** conserve l'historique des analyses.
- **Docker :** exécute l'application dans un conteneur.
- **GitHub Actions :** exécute automatiquement les contrôles de sécurité.
- **Terraform :** déclare et suit le volume Docker utilisé pour la persistance des données.

Docker Compose assure le déploiement du conteneur de staging. Terraform gère le volume Docker existant.

## 5. Pipeline DevSecOps

Le workflow GitHub Actions automatise plusieurs étapes :

1. Récupération du code source.
2. Installation de Python et des dépendances.
3. Détection des secrets avec Gitleaks.
4. Vérification du format et de la configuration Terraform.
5. Analyse Terraform avec Checkov.
6. Exécution des tests unitaires avec Pytest.
7. Analyse du code avec Bandit.
8. Audit des dépendances avec pip-audit.
9. Construction de l'image Docker.
10. Analyse du Dockerfile avec Checkov.
11. Génération du SBOM avec Syft.
12. Analyse de l'image avec Trivy.
13. Génération et archivage du rapport de vulnérabilités.
14. Application d'une règle de qualité bloquant les vulnérabilités critiques détectées par Trivy.
15. Tests dynamiques avec OWASP ZAP.
16. Déploiement et vérification de l'environnement de staging.
17. Publication et signature de l'image sur GHCR.
18. Vérification de la signature avec Cosign.

## 6. Lancer le projet localement

### Prérequis

- Python
- Git
- Docker
- Docker Compose

### Installation

Cloner le dépôt :

```bash
git clone https://github.com/fati-source/DevSecOps-PFA.git
cd DevSecOps-PFA
```

Créer et activer l'environnement virtuel :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Lancer les tests :

```bash
pytest -v
```

Lancer l'application :

```bash
python app/main.py
```

## 7. Environnement Docker de staging

Créer un fichier `.env` local contenant le jeton API :

```env
API_TOKEN=remplacer_par_un_jeton_secret
```

Ne jamais publier ce fichier sur GitHub.

Démarrer l'environnement :

```bash
docker compose -f docker-compose.staging.yml up -d --build
```

Accéder au tableau de bord :

http://localhost:5001/dashboard

Vérifier l'état de santé :

http://localhost:5001/health

Consulter l'historique des scans :

http://localhost:5001/api/scans

Arrêter l'environnement :

```bash
docker compose -f docker-compose.staging.yml down
```

## 8. Infrastructure as Code avec Terraform

Le dossier `terraform/` contient la configuration Terraform qui déclare le volume Docker persistant utilisé par l'application.

Commandes de vérification :

```bash
cd terraform
terraform init
terraform fmt -check
terraform validate
terraform plan
```

La configuration utilise le volume Docker existant. Elle ne déploie pas le conteneur Flask : ce déploiement est assuré par Docker Compose.

## 9. Tableau de bord et rapports

Le tableau de bord SecureFlow permet de consulter :

- Les résultats des analyses de sécurité.
- Les vulnérabilités détectées par Trivy.
- L'historique des scans enregistrés.
- Les rapports de sécurité disponibles.

Le script `scripts/update_trivy_dashboard.sh` permet de récupérer un rapport Trivy publié comme artefact GitHub Actions et d'enregistrer ses résultats dans l'application.

## 10. Tests

Les tests automatisés vérifient notamment :

- Le fonctionnement de la page d'accueil.
- L'état de santé de l'application.
- La consultation des scans.
- L'enregistrement d'un scan.
- Le contrôle du jeton API.
- La validation des données reçues.

## 11. Sécurité

Le projet intègre plusieurs mécanismes de protection :

- Contrôle d'accès à l'API par jeton.
- Comparaison sécurisée du jeton.
- Validation des données entrantes.
- Stockage persistant des résultats.
- Détection des vulnérabilités et des secrets.
- Signature et vérification de l'image Docker.

## 12. Dépôt GitHub

Code source : https://github.com/fati-source/DevSecOps-PFA
