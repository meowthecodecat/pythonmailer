#!/usr/bin/env python3
"""
Utilitaire pour consulter le log des emails envoyés.
"""

import os
import pandas as pd


def view_sent_emails(log_file: str = "sent_emails.csv") -> None:
    """Affiche le contenu du log des emails envoyés."""
    if not os.path.exists(log_file):
        print(f"Aucun fichier de log trouvé : {log_file}")
        print("Aucun email n'a encore été envoyé.")
        return
    
    try:
        df = pd.read_csv(log_file)
        
        if df.empty:
            print("Le fichier de log est vide.")
            return
        
        print(f"=== LOG DES EMAILS ENVOYÉS ({log_file}) ===\n")
        
        # Statistiques générales
        total_emails = len(df)
        sent_emails = len(df[df['status'] == 'sent'])
        error_emails = len(df[df['status'] != 'sent'])
        
        print(f"Total d'emails traités: {total_emails}")
        print(f"Emails envoyés avec succès: {sent_emails}")
        print(f"Emails en erreur: {error_emails}")
        
        # Emails uniques (éviter les doublons si même email envoyé plusieurs fois)
        unique_emails = df['email'].nunique()
        print(f"Adresses email uniques: {unique_emails}")
        
        # Dates
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            earliest = df['timestamp'].min()
            latest = df['timestamp'].max()
            print(f"Période: du {earliest.strftime('%Y-%m-%d %H:%M')} au {latest.strftime('%Y-%m-%d %H:%M')}")
        
        print("\n=== DÉTAIL DES ENVOIS ===")
        
        # Affichage du détail
        for _, row in df.iterrows():
            timestamp = row.get('timestamp', 'N/A')
            email = row['email']
            status = row['status']
            
            status_icon = "✅" if status == "sent" else "❌"
            print(f"{status_icon} {timestamp} | {email} | {status}")
        
        print("\n=== EMAILS UNIQUES ENVOYÉS AVEC SUCCÈS ===")
        sent_unique = df[df['status'] == 'sent']['email'].unique()
        for email in sorted(sent_unique):
            print(f"✅ {email}")
        
        if error_emails > 0:
            print("\n=== EMAILS EN ERREUR ===")
            error_df = df[df['status'] != 'sent']
            for _, row in error_df.iterrows():
                print(f"❌ {row['email']} | {row['status']}")
    
    except Exception as e:
        print(f"Erreur lors de la lecture du fichier : {e}")


def get_sent_emails_list(log_file: str = "sent_emails.csv") -> set[str]:
    """Retourne la liste des emails envoyés avec succès."""
    if not os.path.exists(log_file):
        return set()
    
    try:
        df = pd.read_csv(log_file)
        sent_emails = df[df['status'] == 'sent']['email'].str.lower().unique()
        return set(sent_emails)
    except Exception:
        return set()


def clear_sent_log(log_file: str = "sent_emails.csv", confirm: bool = True) -> None:
    """Supprime le fichier de log (avec confirmation)."""
    if not os.path.exists(log_file):
        print(f"Aucun fichier de log à supprimer : {log_file}")
        return
    
    if confirm:
        response = input(f"Êtes-vous sûr de vouloir supprimer {log_file} ? (oui/non): ")
        if response.lower() not in ['oui', 'o', 'yes', 'y']:
            print("Suppression annulée.")
            return
    
    try:
        os.remove(log_file)
        print(f"Fichier {log_file} supprimé avec succès.")
    except Exception as e:
        print(f"Erreur lors de la suppression : {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--clear":
            clear_sent_log()
        elif sys.argv[1] == "--help":
            print("Usage:")
            print("  python view_sent_emails.py          # Afficher le log")
            print("  python view_sent_emails.py --clear  # Supprimer le log")
            print("  python view_sent_emails.py --help   # Afficher cette aide")
        else:
            print("Option inconnue. Utilisez --help pour voir les options disponibles.")
    else:
        view_sent_emails()