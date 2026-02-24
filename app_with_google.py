import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from openai import OpenAI
from dotenv import load_dotenv
import time
import json

# Import Google tools
from google_tools import (
    create_google_doc as _create_google_doc,
    create_google_sheet as _create_google_sheet,
    create_google_slides as _create_google_slides
)

# Load environment variables
load_dotenv()

# Initialize Slack app
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

# Initialize OpenAI client pointing to Instacart AI Gateway
client = OpenAI(
    base_url="https://aigateway.instacart.tools/unified/pmpal-slack-bot/v1",
    api_key="dummy"  # AI Gateway doesn't require API key
)

# Define tools in OpenAI function calling format
tools = [
    {
        "type": "function",
        "function": {
            "name": "create_google_doc",
            "description": "Create a new Google Doc with the given title and content. Use for text documents, reports, meeting notes, project plans.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the document"
                    },
                    "content": {
                        "type": "string",
                        "description": "The content of the document with proper formatting"
                    }
                },
                "required": ["title", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_google_sheet",
            "description": "Create a new Google Sheet with headers and data. Use for tables, budgets, timelines, trackers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the spreadsheet"
                    },
                    "headers": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of column headers"
                    },
                    "data": {
                        "type": "array",
                        "items": {
                            "type": "array",
                            "items": {"type": "string"}
                        },
                        "description": "List of rows, where each row is a list of cell values"
                    }
                },
                "required": ["title", "headers", "data"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_google_slides",
            "description": "Create a new Google Slides presentation. Use for presentations, pitch decks.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the presentation"
                    },
                    "slides_content": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "body": {"type": "string"}
                            },
                            "required": ["title", "body"]
                        },
                        "description": "List of slides with title and body for each"
                    }
                },
                "required": ["title", "slides_content"]
            }
        }
    }
]

# Tool execution function
def execute_tool(tool_name, arguments):
    """Execute a tool and return the result."""
    try:
        if tool_name == "create_google_doc":
            return _create_google_doc(arguments["title"], arguments["content"])
        elif tool_name == "create_google_sheet":
            return _create_google_sheet(arguments["title"], arguments["headers"], arguments["data"])
        elif tool_name == "create_google_slides":
            return _create_google_slides(arguments["title"], arguments["slides_content"])
        else:
            return f"Unknown tool: {tool_name}"
    except Exception as e:
        return f"Error executing {tool_name}: {str(e)}"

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
    """Handle @pmpal mentions with Google Workspace tools."""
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

        # Add system message
        system_prompt = """You are pmpal, a helpful AI assistant for project managers.

Your capabilities:
- Answer questions about project management, agile, scrum, kanban
- Help with planning, scheduling, and resource allocation
- Provide advice on team management and stakeholder communication
- **Create Google Docs, Sheets, and Slides presentations**

When users ask you to create documents:
1. **Google Docs** - Use for text documents, reports, meeting notes, project plans, RFPs
   - Include clear headings, sections, and formatting in the content
   - Structure content professionally

2. **Google Sheets** - Use for tables, budgets, timelines, trackers, data
   - Always provide headers as a list of column names
   - Provide data as a list of rows (each row is a list)
   - Example: headers=["Task", "Owner", "Status"], data=[["Design", "Alice", "Done"], ["Dev", "Bob", "In Progress"]]

3. **Google Slides** - Use for presentations, pitch decks, training materials
   - Each slide needs a dict with "title" and "body" keys
   - Body can include bullet points separated by \n
   - Example: [{"title": "Q4 Goals", "body": "• Revenue: $5M\n• New customers: 100\n• Product launch"}]

**Important:** When users mention creating documents/spreadsheets/presentations, use the tools!

Examples:
- "create a project plan doc" → use create_google_doc
- "make a budget spreadsheet" → use create_google_sheet with proper structure
- "build a Q4 presentation" → use create_google_slides with multiple slides

Be concise, professional, and actionable in your responses."""

        messages_with_system = [{"role": "system", "content": system_prompt}] + messages

        # Agentic loop for tool use
        response_text = ""
        max_iterations = 5  # Prevent infinite loops

        for iteration in range(max_iterations):
            response = client.chat.completions.create(
                model="claude-3.7-sonnet",
                max_tokens=4096,
                messages=messages_with_system,
                tools=tools
            )

            choice = response.choices[0]

            # Add assistant response to messages
            if choice.message.content:
                response_text += choice.message.content

            # Check if there are tool calls
            if choice.finish_reason == "tool_calls" and choice.message.tool_calls:
                # Execute each tool call
                tool_messages = []
                for tool_call in choice.message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    # Execute the tool
                    result = execute_tool(function_name, function_args)

                    tool_messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": result
                    })

                # Add tool call message and results to conversation
                messages_with_system.append({
                    "role": "assistant",
                    "content": choice.message.content,
                    "tool_calls": choice.message.tool_calls
                })
                messages_with_system.extend(tool_messages)
            else:
                # No more tool calls, we're done
                break

        # Store full conversation (before truncating to MAX_HISTORY)
        if thread_ts not in conversation_store:
            conversation_store[thread_ts] = []
        conversation_store[thread_ts].append({"role": "user", "content": user_message})
        conversation_store[thread_ts].append({"role": "assistant", "content": response_text})

        # Update message with response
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
            say(text=f"❌ Sorry, I encountered an error: {str(e)}", thread_ts=thread_ts)


@app.message("hello")
def handle_hello(message, say):
    """Handle direct messages with 'hello'."""
    say(f"Hello <@{message['user']}>! 👋 I'm pmpal, your AI assistant for project management.\n\n💡 I can now create Google Docs, Sheets, and Slides for you! Just ask:\n• \"Create a project plan doc\"\n• \"Make a budget spreadsheet\"\n• \"Build a Q4 presentation\"\n\nHow can I help you today?")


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
📝 Creating meeting agendas, status reports
⚡ Best practices, frameworks, and methodologies
🎯 Risk management and issue resolution

*🆕 Document Creation:*
📄 **Google Docs** - Reports, plans, meeting notes
📊 **Google Sheets** - Budgets, timelines, trackers
📽️ **Google Slides** - Presentations, pitch decks

*Commands:*
• `/pmpal-help` - Show this help message
• `/pmpal-reset` - Clear conversation history
• `/pmpal-status` - Check connection status

*Example requests:*
• "Create a project kickoff meeting agenda"
• "Make a sprint planning spreadsheet with tasks"
• "Build a Q4 OKR presentation"
• "Help me create a risk register"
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
    status_messages = []

    # Check AI Gateway connection
    try:
        test_response = client.chat.completions.create(
            model="claude-3.7-sonnet",
            max_tokens=10,
            messages=[{"role": "user", "content": "test"}]
        )
        status_messages.append("✅ AI Gateway connected")
    except Exception as e:
        status_messages.append(f"❌ AI Gateway error: {str(e)}")

    # Check Google credentials
    try:
        from google_tools import get_credentials
        get_credentials()
        status_messages.append("✅ Google Workspace credentials valid")
    except FileNotFoundError:
        status_messages.append("⚠️  Google credentials not set up (run setup_google_auth.py)")
    except Exception as e:
        status_messages.append(f"⚠️  Google credentials issue: {str(e)}")

    say("\n".join(status_messages))


@app.event("message")
def handle_direct_message(event, say, logger):
    """Handle direct messages with Google Workspace capabilities."""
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

        # Add system message
        system_prompt = "You are pmpal, a helpful AI assistant for project managers. You can create Google Docs, Sheets, and Slides. Be concise, professional, and actionable."
        messages_with_system = [{"role": "system", "content": system_prompt}] + messages

        # Agentic loop for tool use
        response_text = ""
        max_iterations = 5

        for iteration in range(max_iterations):
            response = client.chat.completions.create(
                model="claude-3.7-sonnet",
                max_tokens=4096,
                messages=messages_with_system,
                tools=tools
            )

            choice = response.choices[0]

            if choice.message.content:
                response_text += choice.message.content

            if choice.finish_reason == "tool_calls" and choice.message.tool_calls:
                tool_messages = []
                for tool_call in choice.message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    result = execute_tool(function_name, function_args)
                    tool_messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": result
                    })

                messages_with_system.append({
                    "role": "assistant",
                    "content": choice.message.content,
                    "tool_calls": choice.message.tool_calls
                })
                messages_with_system.extend(tool_messages)
            else:
                break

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
        say(f"❌ Sorry, I encountered an error: {str(e)}")


# Start the app
if __name__ == "__main__":
    print("=" * 60)
    print("⚡️ pmpal with Google Workspace")
    print("=" * 60)
    print("")

    # Check Google credentials
    try:
        from google_tools import get_credentials
        get_credentials()
        print("✅ Google Workspace: Connected")
    except FileNotFoundError:
        print("⚠️  Google Workspace: Not set up")
        print("   Run: python setup_google_auth.py")
    except Exception as e:
        print(f"⚠️  Google Workspace: {str(e)}")

    print("📱 Connecting to Slack...")
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    print("✅ pmpal is running!")
    print("")
    print("💬 Mention @pmpal in Slack or send a DM")
    print("📄 I can now create Google Docs, Sheets, and Slides!")
    print("🛑 Press Ctrl+C to stop")
    print("")
    handler.start()
