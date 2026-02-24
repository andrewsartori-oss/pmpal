# pmpal - AI Assistant for Project Managers

pmpal is a Slack bot powered by Claude that helps project managers with planning, documentation, and best practices.

## Quick Start (5-10 minutes)

### Step 1: Install Dependencies

```bash
cd pmpal
pip install -r requirements.txt
```

### Step 2: Create Slack App (Manual - 3 minutes)

1. Go to https://api.slack.com/apps
2. Click **"Create New App"** → **"From scratch"**
3. Name: `pmpal`, choose your workspace
4. Click **"Create App"**

### Step 3: Enable Socket Mode

1. In left sidebar → **"Socket Mode"**
2. Toggle **ON**
3. Generate token, name it: `pmpal-socket-token`
4. **Copy the token** (starts with `xapp-...`)
5. Save for next step

### Step 4: Add Bot Permissions

1. In left sidebar → **"OAuth & Permissions"**
2. Scroll to **"Bot Token Scopes"**, add these scopes:
   - `app_mentions:read`
   - `chat:write`
   - `chat:write.public`
   - `channels:history`
   - `groups:history`
   - `im:history`
   - `im:read`
   - `im:write`
   - `mpim:history`
   - `users:read`

3. Scroll up, click **"Install to Workspace"**
4. Click **"Allow"**
5. **Copy the Bot User OAuth Token** (starts with `xoxb-...`)
6. Save for next step

### Step 5: Enable Events

1. In left sidebar → **"Event Subscriptions"**
2. Toggle **ON**
3. Under **"Subscribe to bot events"**, add:
   - `app_mention`
   - `message.channels`
   - `message.groups`
   - `message.im`
4. Click **"Save Changes"**

### Step 6: Add Slash Commands (Optional)

1. In left sidebar → **"Slash Commands"**
2. Create three commands:

   **Command 1:**
   - Command: `/pmpal-help`
   - Description: `Show pmpal help and usage guide`

   **Command 2:**
   - Command: `/pmpal-reset`
   - Description: `Clear conversation history`

   **Command 3:**
   - Command: `/pmpal-status`
   - Description: `Check pmpal connection status`

### Step 7: Configure Environment

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your tokens:
   ```bash
   SLACK_BOT_TOKEN=xoxb-... (from Step 4)
   SLACK_APP_TOKEN=xapp-... (from Step 3)
   ANTHROPIC_API_KEY=sk-ant-... (from https://console.anthropic.com/)
   ```

### Step 8: Start the Bot

```bash
python app.py
```

You should see:
```
⚡️ pmpal is starting...
📱 Connecting to Slack...
✅ pmpal is running!
💬 Mention @pmpal in Slack or send a DM to get started
```

### Step 9: Test in Slack

1. In any channel, type: `/invite @pmpal`
2. Then try: `@pmpal hello`
3. Or send a DM to pmpal

## Usage

### In Channels
```
@pmpal help me create a project timeline
@pmpal what are best practices for sprint planning?
@pmpal create a meeting agenda for a project kickoff
```

### Direct Messages
Just send a message to pmpal - no @ needed!

### Slash Commands
- `/pmpal-help` - Show help
- `/pmpal-reset` - Clear conversation history
- `/pmpal-status` - Check if bot is online

## Features

- 💬 Natural conversation with context memory
- 🧵 Thread-aware (remembers conversation in threads)
- ⚡ Real-time streaming responses
- 📋 Project management expertise
- 🤝 Works in channels and DMs
- 📄 **Create Google Docs** (meeting agendas, project plans, reports)
- 📊 **Create Google Sheets** (budgets, trackers, timelines)
- 📽️ **Create Google Slides** (presentations, pitch decks)

## Troubleshooting

### Bot not responding
- Check `python app.py` is running
- Verify tokens in `.env` are correct
- Make sure Socket Mode is enabled in Slack app settings

### "Not in channel" error
- Type `/invite @pmpal` in the channel
- Or add `chat:write.public` scope (already included above)

### Token errors
- `xoxb-...` = Bot OAuth Token (from OAuth & Permissions)
- `xapp-...` = App Level Token (from Socket Mode)
- Make sure you copied the complete token

### Claude API errors
- Check your API key at https://console.anthropic.com/
- Verify `ANTHROPIC_API_KEY` in `.env` is correct

## What pmpal Can Help With

- 📋 Project planning and organization
- 📊 Agile, Scrum, and Kanban practices
- 👥 Team management and stakeholder communication
- 📝 Meeting agendas, status reports, documentation
- ⚡ Best practices and frameworks (PMBOK, PRINCE2)
- 🎯 Risk management and issue resolution

## Adding Google Workspace Features 🚀

Want pmpal to create Google Docs, Sheets, and Slides? **It's already coded!**

### Quick Setup (10 minutes)

1. **Install Google libraries:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Follow the guide:**
   - **Quick version:** See `GOOGLE_QUICKSTART.md`
   - **Detailed version:** See `GOOGLE_SETUP.md`

3. **Run with Google features:**
   ```bash
   python app_with_google.py
   ```

### What You'll Be Able To Do

Once set up, your team can ask pmpal to:
- **"Create a project kickoff meeting agenda"** → Gets a Google Doc
- **"Make a sprint planning spreadsheet"** → Gets a Google Sheet
- **"Build a Q4 OKR presentation"** → Gets a Google Slides deck

All documents are editable and shareable!

### Examples

See `EXAMPLES.md` for 50+ real examples of what you can create.

## Support

Issues? Questions? Check:
- Slack App Settings: https://api.slack.com/apps
- Claude Console: https://console.anthropic.com/
- Logs in your terminal where `app.py` is running
