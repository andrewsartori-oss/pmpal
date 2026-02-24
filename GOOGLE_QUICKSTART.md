# Quick Start: Adding Google Workspace to pmpal

Already have the basic pmpal bot working? Add Google Docs/Sheets/Slides creation in 10 minutes!

## ✅ Prerequisites

- Basic pmpal is running (`python app.py` works)
- You have a Google account

## 🚀 Quick Setup (3 commands)

### Step 1: Install Google libraries
```bash
pip install -r requirements.txt
```

### Step 2: Get Google credentials

1. Go to https://console.cloud.google.com/
2. Create project: "pmpal"
3. Enable 4 APIs:
   - Google Docs API: https://console.cloud.google.com/apis/library/docs.googleapis.com
   - Google Sheets API: https://console.cloud.google.com/apis/library/sheets.googleapis.com
   - Google Slides API: https://console.cloud.google.com/apis/library/slides.googleapis.com
   - Google Drive API: https://console.cloud.google.com/apis/library/drive.googleapis.com

   (Click "ENABLE" on each)

4. Create OAuth credentials:
   - Go to: https://console.cloud.google.com/apis/credentials
   - Click "OAuth consent screen" → External → Fill in app name "pmpal" → Add your email as test user
   - Click "Credentials" → "Create Credentials" → "OAuth client ID"
   - Type: Desktop app, Name: pmpal
   - Download JSON → Save as `credentials.json` in pmpal folder

### Step 3: Authorize
```bash
python setup_google_auth.py
```

Browser opens → Sign in → Click "Continue" → Done!

### Step 4: Run with Google features
```bash
python app_with_google.py
```

## 🎉 Test It!

In Slack:
```
@pmpal create a project kickoff meeting agenda
```

You should get a Google Doc link! 🎊

## 📚 Full Details

Need help? See `GOOGLE_SETUP.md` for detailed step-by-step instructions.

## 💡 What Changed?

- **Old:** `python app.py` (basic chat bot)
- **New:** `python app_with_google.py` (chat bot + document creation)

You can switch between them anytime!

## 📖 Example Requests

Once working, try:
- "Create a sprint planning spreadsheet"
- "Make a Q4 OKR presentation"
- "Build a risk register with 5 common risks"

See `EXAMPLES.md` for tons more examples!

## 🐛 Troubleshooting

**Browser doesn't open:** Copy the URL from terminal and paste in browser

**"credentials.json not found":** Make sure you saved it in the pmpal folder

**"Access blocked":** Click "Advanced" → "Go to pmpal (unsafe)" - this is normal for testing

**Still stuck?** Check `GOOGLE_SETUP.md` troubleshooting section

---

**Need the detailed guide?** See `GOOGLE_SETUP.md`

**Want examples?** See `EXAMPLES.md`
