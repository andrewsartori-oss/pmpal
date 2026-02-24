# pmpal Setup Checklist

## ✅ What I Did For You
- ✅ Created all code files
- ✅ Written the complete bot
- ✅ Set up project structure
- ✅ Created documentation

## 📋 What You Need To Do (5-10 minutes)

### □ Step 1: Install Dependencies (1 minute)
```bash
cd pmpal
pip install -r requirements.txt
```

### □ Step 2: Create Slack App (3 minutes)
Go to: https://api.slack.com/apps

1. □ Click "Create New App" → "From scratch"
2. □ Name: `pmpal`, choose workspace
3. □ Click "Create App"

### □ Step 3: Get First Token (1 minute)
In your new Slack app:

1. □ Left sidebar → "Socket Mode"
2. □ Toggle ON
3. □ Name token: `pmpal-socket-token`
4. □ **COPY TOKEN** (starts with `xapp-...`)
5. □ Paste somewhere safe (you'll need it in Step 7)

### □ Step 4: Add Permissions (2 minutes)
1. □ Left sidebar → "OAuth & Permissions"
2. □ Add these Bot Token Scopes:
   ```
   app_mentions:read
   chat:write
   chat:write.public
   channels:history
   groups:history
   im:history
   im:read
   im:write
   mpim:history
   users:read
   ```
3. □ Click "Install to Workspace"
4. □ Click "Allow"
5. □ **COPY TOKEN** (starts with `xoxb-...`)
6. □ Paste somewhere safe (you'll need it in Step 7)

### □ Step 5: Enable Events (1 minute)
1. □ Left sidebar → "Event Subscriptions"
2. □ Toggle ON
3. □ Add these bot events:
   ```
   app_mention
   message.channels
   message.groups
   message.im
   ```
4. □ Click "Save Changes"

### □ Step 6: Add Commands (1 minute - OPTIONAL)
1. □ Left sidebar → "Slash Commands"
2. □ Create `/pmpal-help` - Description: "Show help"
3. □ Create `/pmpal-reset` - Description: "Clear history"
4. □ Create `/pmpal-status` - Description: "Check status"

### □ Step 7: Configure Tokens (1 minute)
1. □ Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. □ Edit `.env` with your favorite editor:
   ```bash
   nano .env
   # or
   code .env
   # or
   open .env
   ```

3. □ Add your three tokens:
   ```
   SLACK_BOT_TOKEN=xoxb-... (from Step 4)
   SLACK_APP_TOKEN=xapp-... (from Step 3)
   ANTHROPIC_API_KEY=sk-ant-... (get from https://console.anthropic.com/)
   ```

4. □ Save the file

### □ Step 8: Start pmpal! (30 seconds)
```bash
python app.py
```

Should see:
```
⚡️ pmpal is starting...
📱 Connecting to Slack...
✅ pmpal is running!
```

### □ Step 9: Test in Slack (30 seconds)
1. □ Go to Slack
2. □ In any channel, type: `/invite @pmpal`
3. □ Type: `@pmpal hello`
4. □ You should get a response!

## 🎉 Done!

Your bot is now running. Keep the terminal window open - that's where pmpal is running.

## 🛑 To Stop
Press `Ctrl+C` in the terminal

## 🔄 To Restart
```bash
python app.py
```

## ❓ Having Issues?

Check `README.md` for troubleshooting or look at the terminal output for error messages.

## 🚀 Next Steps

Want to add Google Docs/Sheets/Slides generation?
- I can set that up for you too!
- Just ask and I'll create those files
