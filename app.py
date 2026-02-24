import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from openai import OpenAI
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# Initialize Slack app
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

# Initialize OpenAI client pointing to Instacart AI Gateway
client = OpenAI(
    base_url="https://aigateway.instacart.tools/unified/pmpal-slack-bot/v1",
    api_key="dummy"  # AI Gateway doesn't require API key
)

# Store conversations per thread
conversation_store = {}
MAX_HISTORY = 20  # Keep last 20 messages to manage context

def get_conversation_history(thread_ts):
    """Get or create conversation history for a thread."""
    if thread_ts not in conversation_store:
        conversation_store[thread_ts] = []
    # Return only recent messages to avoid token limits
    return conversation_store[thread_ts][-MAX_HISTORY:]

@app.event("app_mention")
def handle_mention(event, say, logger):
    """Handle @pmpal mentions."""
    try:
        thread_ts = event.get("thread_ts", event["ts"])
        user_message = event["text"]

        # Remove bot mention from message
        user_message = user_message.split(">", 1)[1].strip() if ">" in user_message else user_message

        # Send initial message
        thinking_msg = say(text="🤔 Let me help you with that...", thread_ts=thread_ts)

        # Get conversation history
        messages = get_conversation_history(thread_ts)
        messages.append({"role": "user", "content": user_message})

        # Call Claude via AI Gateway with streaming for better UX
        response_text = ""
        last_update = time.time()

        # Add system message at the beginning
        messages_with_system = [
            {"role": "system", "content": """You are pmpal, a helpful AI assistant for project managers.

Your capabilities:
- Answer questions about project management, agile, scrum, kanban
- Help with planning, scheduling, and resource allocation
- Provide advice on team management and stakeholder communication
- Assist with documentation, meeting agendas, and reports
- Offer best practices and frameworks (PMBOK, PRINCE2, etc.)

Be concise, professional, and actionable. Use bullet points and formatting to make responses scannable."""}
        ] + messages

        stream = client.chat.completions.create(
            model="claude-3.7-sonnet",
            max_tokens=4096,
            messages=messages_with_system,
            stream=True
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                response_text += text

                # Update message every 2 seconds to show progress (avoid rate limits)
                if time.time() - last_update > 2.0:
                    app.client.chat_update(
                        channel=event["channel"],
                        ts=thinking_msg["ts"],
                        text=response_text + " ✍️"
                    )
                    last_update = time.time()

        # Store full conversation (before truncating to MAX_HISTORY)
        if thread_ts not in conversation_store:
            conversation_store[thread_ts] = []
        conversation_store[thread_ts].append({"role": "user", "content": user_message})
        conversation_store[thread_ts].append({"role": "assistant", "content": response_text})

        # Final update with complete response
        app.client.chat_update(
            channel=event["channel"],
            ts=thinking_msg["ts"],
            text=response_text
        )

    except Exception as e:
        logger.error(f"Error handling mention: {e}")
        error_msg = str(e)
        if "rate" in error_msg.lower() or "429" in error_msg:
            say(text="⏳ I'm a bit busy right now. Please try again in a moment.", thread_ts=thread_ts)
        else:
            say(text=f"❌ Sorry, I encountered an error. Please try again.", thread_ts=thread_ts)

@app.message("hello")
def handle_hello(message, say):
    """Handle direct messages with 'hello'."""
    say(f"Hello <@{message['user']}>! 👋 I'm pmpal, your AI assistant for project management. How can I help you today?")

@app.command("/pmpal-help")
def show_help(ack, say):
    """Show help information."""
    ack()
    help_text = """*Welcome to pmpal!* 🚀

*How to use me:*
• Mention me in any channel: `@pmpal your question here`
• Send me a direct message
• I remember context within threads!

*What I can help with:*
📋 Project planning and organization
📊 Sprint planning and agile practices
👥 Team management and stakeholder communication
📝 Creating meeting agendas, status reports, and documentation
⚡ Best practices, frameworks, and methodologies
🎯 Risk management and issue resolution

*Commands:*
• `/pmpal-help` - Show this help message
• `/pmpal-reset` - Clear conversation history
• `/pmpal-status` - Check connection status

*Example questions:*
• "Help me create a project timeline for a 3-month software project"
• "What are best practices for daily standups?"
• "Create a risk register template"
• "How do I handle scope creep?"
"""
    say(help_text)

@app.command("/pmpal-reset")
def reset_conversation(ack, say, command):
    """Reset conversation history."""
    ack()
    channel_id = command.get("channel_id")
    thread_ts = command.get("thread_ts", channel_id)

    if thread_ts in conversation_store:
        conversation_store[thread_ts] = []
        say("🔄 Conversation history cleared! Starting fresh.", thread_ts=thread_ts)
    else:
        say("✨ No history to clear. Let's start a new conversation!")

@app.command("/pmpal-status")
def check_status(ack, say):
    """Check bot status."""
    ack()
    try:
        # Test AI Gateway connection
        test_response = client.chat.completions.create(
            model="claude-3.7-sonnet",
            max_tokens=10,
            messages=[{"role": "user", "content": "test"}]
        )
        say("✅ pmpal is online and connected to Instacart AI Gateway!")
    except Exception as e:
        say(f"⚠️ Status check failed: {str(e)}")

@app.event("message")
def handle_direct_message(event, say, logger):
    """Handle direct messages."""
    # Ignore bot messages and threaded messages handled by app_mention
    if event.get("bot_id") or event.get("thread_ts"):
        return

    # Only handle DMs (channel type will be "im")
    if event.get("channel_type") != "im":
        return

    try:
        user_message = event["text"]
        channel = event["channel"]

        # Get conversation history
        messages = get_conversation_history(channel)
        messages.append({"role": "user", "content": user_message})

        # Send thinking indicator
        thinking_msg = say(text="🤔 Thinking...", channel=channel)

        # Call Claude via AI Gateway with streaming
        response_text = ""
        last_update = time.time()

        # Add system message
        messages_with_system = [
            {"role": "system", "content": "You are pmpal, a helpful AI assistant for project managers. Be concise, professional, and actionable."}
        ] + messages

        stream = client.chat.completions.create(
            model="claude-3.7-sonnet",
            max_tokens=4096,
            messages=messages_with_system,
            stream=True
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                response_text += text

                # Update every 2 seconds
                if time.time() - last_update > 2.0:
                    app.client.chat_update(
                        channel=channel,
                        ts=thinking_msg["ts"],
                        text=response_text + " ✍️"
                    )
                    last_update = time.time()

        # Store conversation
        if channel not in conversation_store:
            conversation_store[channel] = []
        conversation_store[channel].append({"role": "user", "content": user_message})
        conversation_store[channel].append({"role": "assistant", "content": response_text})

        # Final update
        app.client.chat_update(
            channel=channel,
            ts=thinking_msg["ts"],
            text=response_text
        )

    except Exception as e:
        logger.error(f"Error in DM: {e}")
        say(f"❌ Sorry, I encountered an error. Please try again.")

# Start the app
if __name__ == "__main__":
    print("⚡️ pmpal is starting...")
    print("📱 Connecting to Slack...")
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    print("✅ pmpal is running!")
    print("💬 Mention @pmpal in Slack or send a DM to get started")
    print("🛑 Press Ctrl+C to stop")
    handler.start()
