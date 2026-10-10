import json
import os
import sys
import argparse
import getpass
from pathlib import Path
from garminconnect import (
    Garmin,
    GarminConnectAuthenticationError,
    GarminConnectConnectionError,
    GarminConnectTooManyRequestsError,
)

# Default file paths (Mantendo a mesma estrutura que você já tem)
GARMIN_HOME = Path.home() / ".garmin_uploader"
GARMIN_HOME.mkdir(exist_ok=True)
CONFIG_FILE = GARMIN_HOME / "credentials.json"
SESSION_DIR = GARMIN_HOME / "session"
SESSION_DIR.mkdir(exist_ok=True)

def create_credentials():
    """
    Prompts the user for credentials and saves them to a JSON file.
    """
    print(f"Configuration file not found at {CONFIG_FILE}")
    print("Please enter your Garmin Connect credentials:")
    user = input("Email: ").strip()
    password = getpass.getpass("Password: ")
    
    config_data = {"email": user, "password": password}
    
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_data, f, indent=4)
    
    # Garantindo permissões restritas ao arquivo de credenciais
    os.chmod(CONFIG_FILE, 0o600)
    print(f"Credentials saved to {CONFIG_FILE}")
    return config_data

def load_credentials():
    if not CONFIG_FILE.is_file():
        return create_credentials()
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def main():
    parser = argparse.ArgumentParser(description="Upload a FIT file to Garmin Connect using garminconnect lib.")
    parser.add_argument("fit_file", help="Path to the .fit file to upload")
    args = parser.parse_args()

    if not os.path.isfile(args.fit_file):
        print(f"Error: FIT file not found at '{args.fit_file}'")
        sys.exit(1)

    credentials = load_credentials()
    print("Logging into Garmin Connect... This may prompt for MFA if enabled...")

    try:
        # Inicializa o cliente padrão (ele gerencia o token automaticamente no diretório home do usuário ou temporário)
        client = Garmin(
            email=credentials["email"],
            password=credentials["password"]
        )
        
        # Define explicitamente onde ler/salvar os tokens da sessão de forma compatível
        client.token_store = str(SESSION_DIR)
        
        # Realiza o login (reutiliza o token se existir, ou cria um novo)
        client.login()
        
        print(f"Using data file {args.fit_file}...")
        
        # Realiza o upload do arquivo FIT de peso
        client.upload_activity(args.fit_file)
        print("Successfully uploaded the file!")
    except GarminConnectTooManyRequestsError:
        print("\nERROR 429: Too Many Requests.")
        print("Your IP or Account is temporarily rate-limited by Garmin.")
        print("Please log out and log back in via connect.garmin.com in your web browser,")
        print("and leave this script resting for some minutes/hours before retrying.")
        sys.exit(1)
    except (GarminConnectAuthenticationError, GarminConnectConnectionError) as e:
        print(f"Authentication/Connection error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error during execution: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
