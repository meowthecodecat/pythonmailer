#!/usr/bin/env python3
"""
Email marketing tool for sending website improvement proposals.
Supports CSV/Excel contacts, suppress lists, and dry-run mode.
"""

import os
import smtplib
import time
from datetime import datetime
from email.message import EmailMessage
from typing import Dict, Tuple

import pandas as pd
from dotenv import load_dotenv


def load_env() -> Dict[str, str]:
    """Load environment variables with defaults and validation."""
    load_dotenv()
    
    env = {
        "SMTP_HOST": os.getenv("SMTP_HOST", ""),
        "SMTP_PORT": int(os.getenv("SMTP_PORT", "587")),
        "SMTP_USER": os.getenv("SMTP_USER", ""),
        "SMTP_PASS": os.getenv("SMTP_PASS", ""),
        "FROM_NAME": os.getenv("FROM_NAME", ""),
        "FROM_EMAIL": os.getenv("FROM_EMAIL", ""),
        "CONTACTS_PATH": os.getenv("CONTACTS_PATH", ""),
        "DRY_RUN": os.getenv("DRY_RUN", "1"),
        "PAUSE_SEC": float(os.getenv("PAUSE_SEC", "5")),
        "MAX_PER_RUN": int(os.getenv("MAX_PER_RUN", "9999"))
    }
    
    assert env["SMTP_HOST"], "SMTP_HOST must be non-empty"
    assert 1 <= env["SMTP_PORT"] <= 65535, "SMTP_PORT must be between 1 and 65535"
    
    return env


def load_contacts(path: str) -> pd.DataFrame:
    """Load contacts from CSV or Excel file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Contacts file not found: {path}")
    
    if path.lower().endswith('.csv'):
        df = pd.read_csv(path)
    elif path.lower().endswith(('.xlsx', '.xls')):
        df = pd.read_excel(path, engine='openpyxl')
    else:
        raise ValueError(f"Unsupported file format: {path}")
    
    if 'email' not in df.columns:
        raise ValueError("Contacts file must contain an 'email' column")
    
    # Clean and deduplicate
    df['email'] = df['email'].astype(str).str.strip()
    df = df.dropna(subset=['email'])
    df = df[df['email'] != '']
    df = df.drop_duplicates(subset=['email'])
    
    return df


def load_suppress(path: str = "suppress.csv") -> set[str]:
    """Load suppression list from file if it exists."""
    if not os.path.exists(path):
        return set()
    
    try:
        if path.lower().endswith('.csv'):
            df = pd.read_csv(path)
            if 'email' in df.columns:
                emails = df['email'].astype(str).str.strip().str.lower()
            else:
                # Assume single column without header
                emails = df.iloc[:, 0].astype(str).str.strip().str.lower()
        else:
            # Plain text file, one email per line
            with open(path, 'r', encoding='utf-8') as f:
                emails = pd.Series([line.strip().lower() for line in f if line.strip()])
        
        return set(emails.dropna())
    except Exception:
        return set()


def load_sent_emails(path: str = "sent_emails.csv") -> set[str]:
    """Load previously sent emails from log file."""
    if not os.path.exists(path):
        return set()
    
    try:
        df = pd.read_csv(path)
        if 'email' in df.columns:
            emails = df['email'].astype(str).str.strip().str.lower()
            return set(emails.dropna())
    except Exception:
        pass
    
    return set()


def log_sent_email(email: str, status: str, path: str = "sent_emails.csv") -> None:
    """Log sent email to CSV file with timestamp."""
    from datetime import datetime
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Check if file exists to determine if we need headers
    file_exists = os.path.exists(path)
    
    # Prepare data
    data = {
        'timestamp': timestamp,
        'email': email,
        'status': status,
        'subject': "Proposition d'amélioration de votre site web"
    }
    
    # Create DataFrame
    df = pd.DataFrame([data])
    
    # Append to file
    df.to_csv(path, mode='a', header=not file_exists, index=False)


def build_bodies() -> Tuple[str, str]:
    """Build email body content in text and HTML formats."""
    text_body = """Bonjour,

Je conçois et modernise des sites web pour les entreprises locales souhaitant améliorer leur image et leur visibilité en ligne.
Un site plus clair et mieux structuré permet d'être mieux référencé sur Google et d'attirer plus de contacts qualifiés.

Je peux vous proposer une refonte complète, adaptée à vos besoins et à votre budget, sans engagement avant validation du projet.

Cela pourrait-il vous intéresser d'en discuter rapidement pour voir ce qui serait pertinent pour vous ?

Cordialement,
Arthur REICHARD
06 62 32 50 27
Astraia
astraia.vercel.app"""

    html_body = """<p>Bonjour,</p>
<p>Je conçois et modernise des sites web pour les entreprises locales souhaitant améliorer leur image et leur visibilité en ligne.<br>
Un site plus clair et mieux structuré permet d'être mieux référencé sur Google et d'attirer plus de contacts qualifiés.</p>
<p>Je peux vous proposer une refonte complète, adaptée à vos besoins et à votre budget, sans engagement avant validation du projet.</p>
<p>Cela pourrait-il vous intéresser d'en discuter rapidement pour voir ce qui serait pertinent pour vous ?</p>
<p>Cordialement,<br>
Arthur REICHARD<br>
06 62 32 50 27<br>
<strong>Astraia</strong><br>
<a href="https://astraia.vercel.app">astraia.vercel.app</a>
</p>"""
    
    return text_body, html_body


def send_email(smtp: smtplib.SMTP, from_name: str, from_email: str, to_email: str, 
               subject: str, text_body: str, html_body: str) -> None:
    """Send a multipart email message."""
    msg = EmailMessage()
    msg['From'] = f"{from_name} <{from_email}>"
    msg['To'] = to_email
    msg['Subject'] = subject
    
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")
    
    smtp.send_message(msg)


def main() -> None:
    """Main execution function."""
    # Load configuration
    env = load_env()
    
    # Load contacts and suppress list
    df = load_contacts(env["CONTACTS_PATH"])
    suppressed = load_suppress()
    sent_emails = load_sent_emails()
    
    # Filter out suppressed emails and already sent emails
    initial_count = len(df)
    df = df[~df['email'].str.lower().isin(suppressed)]
    suppressed_count = initial_count - len(df)
    
    df = df[~df['email'].str.lower().isin(sent_emails)]
    already_sent_count = initial_count - len(df) - suppressed_count
    
    # Limit to MAX_PER_RUN
    df = df.head(env["MAX_PER_RUN"])
    
    print(f"Loaded {initial_count} contacts")
    if suppressed_count > 0:
        print(f"Filtered out {suppressed_count} suppressed emails")
    if already_sent_count > 0:
        print(f"Skipped {already_sent_count} already sent emails")
    print(f"Processing {len(df)} contacts")
    
    # Build email content
    text_body, html_body = build_bodies()
    subject = "Proposition d'amélioration de votre site web"
    
    if env["DRY_RUN"] == "1":
        print("\n=== DRY RUN MODE ===")
        for _, row in df.iterrows():
            print(f"Would send to: {row['email']}")
            print(f"Preview: {text_body[:200]}...")
            print("-" * 50)
        print(f"\nDry run complete. Would send {len(df)} emails.")
        return
    
    # Send emails
    sent_count = 0
    error_count = 0
    
    try:
        with smtplib.SMTP(env["SMTP_HOST"], env["SMTP_PORT"]) as smtp:
            smtp.starttls()
            smtp.login(env["SMTP_USER"], env["SMTP_PASS"])
            
            for _, row in df.iterrows():
                try:
                    send_email(
                        smtp=smtp,
                        from_name=env["FROM_NAME"],
                        from_email=env["FROM_EMAIL"],
                        to_email=row['email'],
                        subject=subject,
                        text_body=text_body,
                        html_body=html_body
                    )
                    print(f"[OK] {row['email']}")
                    sent_count += 1
                    log_sent_email(row['email'], "sent")
                    
                except Exception as e:
                    print(f"[ERR] {row['email']}: {str(e)}")
                    error_count += 1
                    log_sent_email(row['email'], f"error: {str(e)}")
                
                # Pause between emails
                if env["PAUSE_SEC"] > 0:
                    time.sleep(env["PAUSE_SEC"])
    
    except Exception as e:
        print(f"SMTP connection error: {e}")
        return
    
    print("\n=== SUMMARY ===")
    print(f"Sent: {sent_count}")
    print(f"Errors: {error_count}")
    print(f"Total: {sent_count + error_count}")
    if sent_count > 0 or error_count > 0:
        print("Log saved to: sent_emails.csv")


if __name__ == "__main__":
    main()