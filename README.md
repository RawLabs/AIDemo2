# 🧠 AI Memory Demo-cation

An interactive educational tool that demonstrates how AI memory management works, built with Streamlit and the OpenAI API.

## Quick start

After [installation](#installation), launch the demo:

```bash
streamlit run aidemo2_app.py
```

1. Open the local address printed by Streamlit and choose a **Demo Scenario**
   in the sidebar, such as Basic Conversation or Story Building.
2. Send a few chat messages and watch the token/context display. Lower the
   **Context Window Size** to see older messages move into the **Memory Bank** sooner.
3. Retrieve a stored memory to bring it back into the active context.
   Use **Reset Demo** to start again.

This is a deliberately small, app-managed context window for teaching. Responses
use your configured OpenAI account; displayed costs use bundled estimates.

## Installation

You need Python with `venv` support and an OpenAI API key for the configured model.

```bash
git clone https://github.com/RawLabs/AIDemo-cation2.git
cd AIDemo-cation2
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key-here"
streamlit run aidemo2_app.py
```

The app also reads `OPENAI_API_KEY` from a local `.env` file or Streamlit secrets.
Keep your actual key out of Git. Demo scenarios, context limits, model selection,
and cost estimates are configured in `src/settings.py`.

## 🎯 What This Teaches

- **Context Windows**: How AI can only "remember" a limited number of recent messages
- **Token Limits**: Visual representation of token usage and capacity
- **Memory Management**: How older messages get moved to external storage
- **Memory Retrieval**: How stored memories can be brought back into context
- **Real-world AI Behavior**: Why AI sometimes "forgets" earlier parts of conversations

## ✨ Features

- 📊 Real-time token usage visualization
- 🏦 Memory bank showing stored conversations
- 🔄 Interactive memory retrieval system
- 💰 Cost tracking and rate limiting
- 🎓 Educational explanations of AI memory concepts
- 🎛️ Multiple demo scenarios (conversation, storytelling, fact learning)

## 🚀 Perfect For

- Students learning about AI/ML
- Developers working with LLMs
- Anyone curious about how AI "thinks" and "remembers"
- Educational demonstrations and workshops
