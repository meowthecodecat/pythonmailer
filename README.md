# PythonMailer

Outil d'envoi d'emails en masse pour propositions commerciales de création/refonte de sites web.

## 🚀 Fonctionnalités

- Envoi d'emails personnalisés en français
- Support CSV et Excel pour les contacts
- Liste de suppression pour éviter certains emails
- Système de log des envois (évite les doublons)
- Mode dry-run pour tester
- Pause configurable entre envois
- Emails multipart (texte + HTML)

## 📋 Prérequis

- Python 3.10+
- Compte email SMTP (Gmail, Outlook, etc.)

## ⚡ Installation

1. Cloner le repository
```bash
git clone <url-du-repo>
cd PythonMailer
```

2. Créer un environnement virtuel
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

3. Installer les dépendances
```bash
pip install pandas python-dotenv openpyxl
```

## 🔧 Configuration

Créer un fichier `.env` avec vos paramètres SMTP :

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=votre.email@gmail.com
SMTP_PASS=votre_mot_de_passe_app
FROM_NAME=Votre Nom
FROM_EMAIL=votre.email@gmail.com
CONTACTS_PATH=contacts.csv
DRY_RUN=1
PAUSE_SEC=5
MAX_PER_RUN=9999
```

## 📊 Format des contacts

Créer un fichier `contacts.csv` avec une seule colonne :

```csv
email
contact1@exemple.com
contact2@exemple.com
contact3@exemple.com
```

Formats supportés : `.csv`, `.xlsx`, `.xls`

## 🚫 Liste de suppression (optionnel)

Créer un fichier `suppress.csv` pour exclure certains emails :

```csv
email
spam@exemple.com
noreply@exemple.com
```

## 🎯 Utilisation

### Test (recommandé)
```bash
# Avec DRY_RUN=1 dans .env
python send_mailer.py
```

### Envoi réel
```bash
# Changer DRY_RUN=0 dans .env
python send_mailer.py
```

### Consulter les envois
```bash
# Voir le log des emails envoyés
python view_sent_emails.py

# Supprimer le log
python view_sent_emails.py --clear
```

## 📧 Contenu de l'email

**Sujet :** "Proposition d'amélioration de votre site web"

**Message :** Proposition de refonte/création de site web pour entreprises locales avec signature Astraia.

## 🔒 Sécurité

- Le fichier `.env` contient vos identifiants → **jamais dans Git**
- Les fichiers de contacts sont exclus du versioning
- Les logs d'envoi sont locaux uniquement

## 📁 Structure

```
PythonMailer/
├── send_mailer.py       # Script principal
├── view_sent_emails.py  # Utilitaire de consultation
├── .env                 # Configuration (à créer)
├── contacts.csv         # Liste des contacts (à créer)
├── suppress.csv         # Liste d'exclusion (optionnel)
├── sent_emails.csv      # Log automatique des envois
└── .venv/              # Environnement virtuel
```

## ⚙️ Options avancées

- `MAX_PER_RUN` : Limite le nombre d'emails par exécution
- `PAUSE_SEC` : Pause en secondes entre chaque envoi
- `DRY_RUN` : Mode test (1) ou envoi réel (0)

## 🆘 Dépannage

### Gmail
- Utiliser un "mot de passe d'application" plutôt que votre mot de passe principal
- Activer l'authentification à 2 facteurs si nécessaire

### Outlook/Hotmail
- `SMTP_HOST=smtp-mail.outlook.com`
- `SMTP_PORT=587`

## 📝 License

Projet personnel - Usage commercial autorisé pour Astraia.