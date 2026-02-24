"""
Google OAuth setup for pmpal.
Run this script once to authorize pmpal to create Google Docs, Sheets, and Slides.
"""

import os
import json
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Scopes needed for creating documents
SCOPES = [
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/presentations',
    'https://www.googleapis.com/auth/drive.file'
]


def setup_credentials():
    """Run OAuth flow to get Google credentials."""
    creds = None

    # Check if we already have valid credentials
    if os.path.exists('token.json'):
        print("📄 Found existing token.json")
        try:
            with open('token.json', 'r') as f:
                token_data = json.load(f)
            creds = Credentials.from_authorized_user_info(token_data, SCOPES)
            print("✅ Existing credentials are valid!")
            return
        except Exception as e:
            print(f"⚠️  Existing credentials invalid: {e}")
            print("🔄 Creating new credentials...")

    # Check if credentials.json exists
    if not os.path.exists('credentials.json'):
        print("\n❌ Error: credentials.json not found!")
        print("\n📋 To get credentials.json:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project (or select existing)")
        print("3. Enable these APIs:")
        print("   - Google Docs API")
        print("   - Google Sheets API")
        print("   - Google Slides API")
        print("   - Google Drive API")
        print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth client ID'")
        print("5. Application type: 'Desktop app'")
        print("6. Name it 'pmpal'")
        print("7. Download the JSON file")
        print("8. Save it as 'credentials.json' in this folder")
        print("\nThen run this script again.\n")
        return

    # Run OAuth flow
    print("\n🔐 Starting Google OAuth flow...")
    print("📱 Your browser will open. Please authorize pmpal.")
    print("")

    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json',
            SCOPES,
            redirect_uri='http://localhost:8080/'
        )

        # This will open a browser window
        creds = flow.run_local_server(port=8080)

        # Save the credentials
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

        print("\n✅ Google credentials set up successfully!")
        print("📄 Saved to token.json")
        print("\n🚀 You can now run: python app_with_google.py")
        print("")

    except Exception as e:
        print(f"\n❌ Error during OAuth flow: {e}")
        print("\nTroubleshooting:")
        print("- Make sure credentials.json is valid")
        print("- Check that you enabled all required APIs")
        print("- Try using a different port: flow.run_local_server(port=8081)")
        print("")


if __name__ == '__main__':
    print("=" * 60)
    print("pmpal Google Workspace Setup")
    print("=" * 60)
    print("")
    setup_credentials()
