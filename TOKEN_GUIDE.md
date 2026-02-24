# Where To Find Your Tokens

## 🔑 Token 1: SLACK_APP_TOKEN (xapp-...)

**Location:** Slack App Settings → Socket Mode

1. Go to https://api.slack.com/apps
2. Click on your "pmpal" app
3. Left sidebar → Click "Socket Mode"
4. You should see a token that starts with `xapp-...`
5. If you don't see one:
   - Toggle Socket Mode ON
   - Click "Generate"
   - Name it "pmpal-socket-token"
   - Copy the token

**Looks like:** `xapp-1-A01234ABCDE-1234567890123-abc123def456...`

---

## 🔑 Token 2: SLACK_BOT_TOKEN (xoxb-...)

**Location:** Slack App Settings → OAuth & Permissions

1. Go to https://api.slack.com/apps
2. Click on your "pmpal" app
3. Left sidebar → Click "OAuth & Permissions"
4. At the top, you'll see "Bot User OAuth Token"
5. Click "Copy"

**Looks like:** `xoxb-XXXX-YYYY-ZZZZ` (starts with xoxb-)

**Important:** If you don't see a token here, you need to:
1. Scroll down to "Scopes" → "Bot Token Scopes"
2. Add the required scopes (see SETUP_CHECKLIST.md)
3. Scroll back up
4. Click "Install to Workspace"
5. Then the token will appear

---

## 🔑 Token 3: ANTHROPIC_API_KEY (sk-ant-...)

**Location:** Claude Console

1. Go to https://console.anthropic.com/
2. Sign in (or create account)
3. Click "API Keys" in the left sidebar
4. Click "Create Key"
5. Name it "pmpal"
6. Copy the key

**Looks like:** `sk-ant-api03-abc123...`

**Important:** This key is shown only once! Save it immediately.

---

## 📝 Adding Tokens to .env

Once you have all three tokens, open `.env` file:

```bash
nano .env
# or
code .env
# or
open .env
```

Paste your tokens:

```
SLACK_BOT_TOKEN=xoxb-YOUR-ACTUAL-TOKEN-HERE
SLACK_APP_TOKEN=xapp-YOUR-ACTUAL-TOKEN-HERE
ANTHROPIC_API_KEY=sk-ant-YOUR-ACTUAL-KEY-HERE
```

**Important:**
- Replace the entire placeholder (including "YOUR-ACTUAL-TOKEN-HERE")
- Don't add quotes around the tokens
- Don't add spaces
- Make sure each token is on its own line

Save the file and you're done! ✅

---

## 🔒 Security Note

Never share these tokens or commit `.env` to git. The `.gitignore` file is already set up to protect you.
