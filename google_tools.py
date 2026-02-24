"""
Google Workspace tools for pmpal.
Enables creation of Google Docs, Sheets, and Slides.
"""

import os
import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


def get_credentials():
    """Load Google OAuth credentials."""
    if not os.path.exists('token.json'):
        raise FileNotFoundError(
            "Google credentials not found. Run: python setup_google_auth.py"
        )

    with open('token.json', 'r') as f:
        token_data = json.load(f)

    creds = Credentials.from_authorized_user_info(
        token_data,
        [
            'https://www.googleapis.com/auth/documents',
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/presentations',
            'https://www.googleapis.com/auth/drive.file'
        ]
    )

    return creds


def create_google_doc(title: str, content: str) -> str:
    """Create a new Google Doc with the given title and content.

    Args:
        title: The title of the document
        content: The content to add to the document (can include headings, paragraphs, lists)

    Returns:
        A message with the document URL or error details
    """
    try:
        creds = get_credentials()
        docs_service = build('docs', 'v1', credentials=creds)
        drive_service = build('drive', 'v3', credentials=creds)

        # Create document
        doc = docs_service.documents().create(body={'title': title}).execute()
        doc_id = doc.get('documentId')

        # Add content
        requests = [{
            'insertText': {
                'location': {'index': 1},
                'text': content
            }
        }]

        docs_service.documents().batchUpdate(
            documentId=doc_id,
            body={'requests': requests}
        ).execute()

        # Make it editable by anyone with the link
        drive_service.permissions().create(
            fileId=doc_id,
            body={
                'type': 'anyone',
                'role': 'writer',
                'allowFileDiscovery': False
            }
        ).execute()

        doc_url = f"https://docs.google.com/document/d/{doc_id}/edit"
        return f"✅ Created Google Doc: '{title}'\n🔗 {doc_url}\n\nThe document is editable by anyone with the link."

    except FileNotFoundError as e:
        return f"❌ Google credentials not set up. Please run: python setup_google_auth.py\nError: {str(e)}"
    except HttpError as e:
        return f"❌ Google API error: {e.reason}"
    except Exception as e:
        return f"❌ Error creating document: {str(e)}"


def create_google_sheet(title: str, headers: list[str], data: list[list]) -> str:
    """Create a new Google Sheet with the given title, headers, and data.

    Args:
        title: The title of the spreadsheet
        headers: List of column headers (e.g., ["Name", "Email", "Status"])
        data: List of rows, where each row is a list of cell values (e.g., [["John", "john@example.com", "Active"], ["Jane", "jane@example.com", "Active"]])

    Returns:
        A message with the spreadsheet URL or error details
    """
    try:
        creds = get_credentials()
        sheets_service = build('sheets', 'v4', credentials=creds)
        drive_service = build('drive', 'v3', credentials=creds)

        # Prepare row data
        all_rows = [headers] + data

        # Create spreadsheet
        spreadsheet = {
            'properties': {'title': title},
            'sheets': [{
                'properties': {
                    'title': 'Sheet1',
                    'gridProperties': {
                        'rowCount': len(all_rows),
                        'columnCount': len(headers)
                    }
                }
            }]
        }

        result = sheets_service.spreadsheets().create(body=spreadsheet).execute()
        sheet_id = result.get('spreadsheetId')

        # Add data
        body = {'values': all_rows}
        sheets_service.spreadsheets().values().update(
            spreadsheetId=sheet_id,
            range='Sheet1!A1',
            valueInputOption='RAW',
            body=body
        ).execute()

        # Format header row (bold, background color)
        requests = [
            {
                'repeatCell': {
                    'range': {
                        'sheetId': 0,
                        'startRowIndex': 0,
                        'endRowIndex': 1
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'backgroundColor': {'red': 0.9, 'green': 0.9, 'blue': 0.9},
                            'textFormat': {'bold': True}
                        }
                    },
                    'fields': 'userEnteredFormat(backgroundColor,textFormat)'
                }
            }
        ]

        sheets_service.spreadsheets().batchUpdate(
            spreadsheetId=sheet_id,
            body={'requests': requests}
        ).execute()

        # Make editable by anyone with the link
        drive_service.permissions().create(
            fileId=sheet_id,
            body={
                'type': 'anyone',
                'role': 'writer',
                'allowFileDiscovery': False
            }
        ).execute()

        sheet_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"
        return f"✅ Created Google Sheet: '{title}'\n🔗 {sheet_url}\n\nSpreadsheet has {len(headers)} columns and {len(data)} rows of data. Editable by anyone with the link."

    except FileNotFoundError as e:
        return f"❌ Google credentials not set up. Please run: python setup_google_auth.py\nError: {str(e)}"
    except HttpError as e:
        return f"❌ Google API error: {e.reason}"
    except Exception as e:
        return f"❌ Error creating spreadsheet: {str(e)}"


def create_google_slides(title: str, slides_content: list[dict]) -> str:
    """Create a new Google Slides presentation with multiple slides.

    Args:
        title: The title of the presentation
        slides_content: List of slide dictionaries, each with "title" and "body" keys
                       Example: [{"title": "Introduction", "body": "Welcome to our presentation"},
                                {"title": "Key Points", "body": "Point 1\\nPoint 2\\nPoint 3"}]

    Returns:
        A message with the presentation URL or error details
    """
    try:
        creds = get_credentials()
        slides_service = build('slides', 'v1', credentials=creds)
        drive_service = build('drive', 'v3', credentials=creds)

        # Create presentation
        presentation = {'title': title}
        result = slides_service.presentations().create(body=presentation).execute()
        presentation_id = result.get('presentationId')

        # Get the presentation to find the default slide ID
        presentation = slides_service.presentations().get(
            presentationId=presentation_id
        ).execute()

        # Delete the default blank slide if it exists
        slides = presentation.get('slides', [])
        requests = []

        if slides:
            requests.append({
                'deleteObject': {
                    'objectId': slides[0]['objectId']
                }
            })

        # Create new slides with content
        for i, slide_data in enumerate(slides_content):
            slide_id = f'slide_{i}'
            page_id = f'page_{i}'

            # Create slide with TITLE_AND_BODY layout
            requests.append({
                'createSlide': {
                    'objectId': slide_id,
                    'insertionIndex': i,
                    'slideLayoutReference': {
                        'predefinedLayout': 'TITLE_AND_BODY'
                    },
                    'placeholderIdMappings': [
                        {
                            'layoutPlaceholder': {'type': 'TITLE'},
                            'objectId': f'{slide_id}_title'
                        },
                        {
                            'layoutPlaceholder': {'type': 'BODY'},
                            'objectId': f'{slide_id}_body'
                        }
                    ]
                }
            })

            # Add title text
            requests.append({
                'insertText': {
                    'objectId': f'{slide_id}_title',
                    'text': slide_data.get('title', f'Slide {i+1}'),
                    'insertionIndex': 0
                }
            })

            # Add body text
            requests.append({
                'insertText': {
                    'objectId': f'{slide_id}_body',
                    'text': slide_data.get('body', ''),
                    'insertionIndex': 0
                }
            })

        # Execute all requests
        if requests:
            slides_service.presentations().batchUpdate(
                presentationId=presentation_id,
                body={'requests': requests}
            ).execute()

        # Make editable by anyone with the link
        drive_service.permissions().create(
            fileId=presentation_id,
            body={
                'type': 'anyone',
                'role': 'writer',
                'allowFileDiscovery': False
            }
        ).execute()

        slides_url = f"https://docs.google.com/presentation/d/{presentation_id}/edit"
        return f"✅ Created Google Slides: '{title}'\n🔗 {slides_url}\n\nPresentation has {len(slides_content)} slides. Editable by anyone with the link."

    except FileNotFoundError as e:
        return f"❌ Google credentials not set up. Please run: python setup_google_auth.py\nError: {str(e)}"
    except HttpError as e:
        return f"❌ Google API error: {e.reason}"
    except Exception as e:
        return f"❌ Error creating presentation: {str(e)}"
