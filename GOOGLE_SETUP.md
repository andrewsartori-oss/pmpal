# Google Workspace Setup for pmpal

This guide shows you how to enable pmpal to create Google Docs, Sheets, and Slides.

## Prerequisites

✅ Basic pmpal setup complete (basic bot working)
✅ You have a Google account

**Time required:** 10-15 minutes

---

## Step 1: Install Google Dependencies (1 minute)

```bash
cd pmpal
pip install -r requirements.txt
```

This installs the Google API libraries.

---

## Step 2: Create Google Cloud Project (5 minutes)

### 2.1 Create Project

1. Go to https://console.cloud.google.com/
2. Sign in with your Google account
3. Click the project dropdown (top left, next to "Google Cloud")
4. Click **"NEW PROJECT"**
5. Project name: `pmpal`
6. Click **"CREATE"**
7. Wait for the project to be created (30 seconds)
8. Make sure the new project is selected in the dropdown

### 2.2 Enable APIs

You need to enable 4 APIs:

1. In the search bar at the top, type: **"Google Docs API"**
2. Click on "Google Docs API"
3. Click **"ENABLE"**
4. Wait for it to enable

Repeat for these APIs:
- **Google Sheets API**
- **Google Slides API**
- **Google Drive API**

**Shortcut:** Go directly to:
- https://console.cloud.google.com/apis/library/docs.googleapis.com
- https://console.cloud.google.com/apis/library/sheets.googleapis.com
- https://console.cloud.google.com/apis/library/slides.googleapis.com
- https://console.cloud.google.com/apis/library/drive.googleapis.com

Click "ENABLE" on each.

---

## Step 3: Create OAuth Credentials (5 minutes)

### 3.1 Configure OAuth Consent Screen

1. In Google Cloud Console, go to: **APIs & Services** → **OAuth consent screen**
   - Or visit: https://console.cloud.google.com/apis/credentials/consent
2. Choose **"External"** (unless you have a Google Workspace account)
3. Click **"CREATE"**

4. Fill in the required fields:
   - **App name:** `pmpal`
   - **User support email:** Your email
   - **Developer contact email:** Your email
5. Click **"SAVE AND CONTINUE"**

6. On "Scopes" page, click **"SAVE AND CONTINUE"** (no need to add scopes manually)

7. On "Test users" page:
   - Click **"+ ADD USERS"**
   - Add your email address
   - Click **"ADD"**
   - Click **"SAVE AND CONTINUE"**

8. Review and click **"BACK TO DASHBOARD"**

### 3.2 Create Credentials

1. Go to: **APIs & Services** → **Credentials**
   - Or visit: https://console.cloud.google.com/apis/credentials
2. Click **"+ CREATE CREDENTIALS"** (at the top)
3. Select **"OAuth client ID"**

4. Configure:
   - **Application type:** Desktop app
   - **Name:** `pmpal`
5. Click **"CREATE"**

6. A popup appears with your credentials
   - Click **"DOWNLOAD JSON"**
   - This downloads a file like `client_secret_XXXXX.json`

7. **IMPORTANT:** Rename this file to `credentials.json` and move it to your pmpal folder:
   ```bash
   mv ~/Downloads/client_secret_*.json ~/pmpal/credentials.json
   ```

---

## Step 4: Authorize pmpal (3 minutes)

Now run the authorization script:

```bash
cd pmpal
python setup_google_auth.py
```

**What happens:**
1. A browser window opens
2. Google asks you to sign in (if not already)
3. Google shows: "pmpal wants to access your Google Account"
4. Click **"Continue"** (or **"Advanced"** → **"Go to pmpal (unsafe)"** if you see a warning)
5. Review permissions and click **"Continue"**
6. You'll see "The authentication flow has completed"
7. Close the browser tab

**In the terminal, you should see:**
```
✅ Google credentials set up successfully!
📄 Saved to token.json
```

---

## Step 5: Test Google Integration (1 minute)

Start pmpal with Google features:

```bash
python app_with_google.py
```

You should see:
```
⚡️ pmpal with Google Workspace
============================================================

✅ Google Workspace: Connected
📱 Connecting to Slack...
✅ pmpal is running!
```

If you see "⚠️ Google Workspace: Not set up", go back to Step 4.

---

## Step 6: Test in Slack (1 minute)

In Slack, try these commands:

### Test 1: Create a Google Doc
```
@pmpal create a project kickoff meeting agenda
```

pmpal should create a Google Doc and give you a link!

### Test 2: Create a Google Sheet
```
@pmpal make a sprint planning spreadsheet with columns for Task, Owner, Status, and Priority
```

### Test 3: Create a Google Slides presentation
```
@pmpal create a Q4 OKR presentation with 3 slides: Introduction, Key Objectives, and Success Metrics
```

---

## 🎉 You're Done!

pmpal can now create Google Workspace documents!

---

## Example Requests

Here are more examples to try:

### Google Docs
- "Create a project charter document for a mobile app"
- "Make a meeting notes template"
- "Create a PRD for a new feature"

### Google Sheets
- "Make a project budget tracker"
- "Create a risk register spreadsheet"
- "Build a team capacity planning sheet"

### Google Slides
- "Create a sprint review presentation"
- "Make a quarterly business review deck"
- "Build a training presentation on agile methodology"

---

## Troubleshooting

### "credentials.json not found"
- Make sure you downloaded the OAuth credentials from Google Cloud Console
- Make sure you renamed it to exactly `credentials.json`
- Make sure it's in the pmpal folder

### "token.json not found"
- Run `python setup_google_auth.py` again
- Complete the browser authorization flow

### "Access blocked: pmpal has not completed the Google verification"
- This is normal for testing
- Click "Advanced" → "Go to pmpal (unsafe)"
- For production use, you'd need to verify the app with Google

### Browser doesn't open during authorization
- The script prints a URL
- Copy and paste it into your browser manually

### "redirect_uri_mismatch" error
- In Google Cloud Console, go to Credentials
- Edit your OAuth client
- Add `http://localhost:8080/` to "Authorized redirect URIs"
- Try again

### Documents created but can't access them
- Check the links pmpal provides
- Make sure you're signed into the same Google account
- Documents are created with "anyone with link can edit" permissions

---

## Security Notes

### What files to protect:
- `credentials.json` - Your OAuth client credentials
- `token.json` - Your authorized access token
- `.env` - Your API keys

These are already in `.gitignore` so they won't be committed to git.

### Permissions:
pmpal has access to:
- Create documents (Docs, Sheets, Slides)
- Read/write files it creates
- **Does NOT have access to your existing documents**

### Revoking access:
If you want to revoke pmpal's access:
1. Go to https://myaccount.google.com/permissions
2. Find "pmpal"
3. Click "Remove Access"

---

## Using the Right Version

- **Basic bot (no Google):** `python app.py`
- **With Google features:** `python app_with_google.py`

You can switch between them anytime!

---

## Next Steps

Your pmpal bot now has full Google Workspace integration! Your project managers can:
- ✅ Ask questions about project management
- ✅ Get advice and best practices
- ✅ Create professional documents instantly
- ✅ Generate spreadsheets with proper formatting
- ✅ Build presentations with multiple slides

All from Slack! 🚀
