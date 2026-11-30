# EngineeringTutor

**A simple single-agent LLM tutor for undergraduate engineering education.**

EngineeringTutor is a conversational AI application that explains technical concepts in simple language and guides students through problems step by step. It uses one LLM-based tutor rather than a multi-agent architecture.

## Features

- Simple, step-by-step concept explanations.
- Worked examples and engineering applications.
- Guided problem solving rather than answers only.
- Short questions to check student understanding.
- Feedback and clarification when a student makes a mistake.
- Conversation context within the active Chainlit session.
- Subject selection using a chat command.

## Technology

- Python
- Chainlit for the chat interface
- LangChain for model integration and message handling
- OpenAI-compatible chat model (default: `gpt-4o-mini`)

## Requirements

- Python 3.10–3.12 recommended
- An OpenAI API key
- Internet access to call the configured model API

## Run locally on Windows

Open PowerShell or Command Prompt in this project directory.

### 1. Create and activate a virtual environment

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure the API key

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace `your-openai-api-key` with your own API key.

**Do not upload `.env` or expose your API key on GitHub.**

### 4. Start the application

```powershell
chainlit run app.py
```

Open the local URL printed in the terminal, normally:

`http://localhost:8000`

## Using the tutor

- Ask a question directly, for example: `Explain the concept of convolution.`
- Set a subject: `/topic Signals and Systems`
- Check the current subject: `/topic`
- Clear the active conversation: `/reset`
- Show help: `/help`

## Current limitations

This is an initial, single-agent prototype.

- Conversation history is kept only in the active session; it is not persistent across sessions.
- It does not yet include document upload, retrieval-augmented generation (RAG), student accounts, long-term learner profiles, or formal learning analytics.
- Model responses depend on the configured LLM and should be checked for technical accuracy.

## Planned extensions

1. Upload lecture notes and answer questions using RAG.
2. Store student learning progress between sessions.
3. Adapt explanations and practice questions to student performance.
4. Evaluate answer quality and learning outcomes using a defined test set.

## Project origin and attribution

This repository is a simplified single-tutor adaptation inspired by the open-source project [AI Tutor: A Multi-Agent Educational Assistant](https://github.com/Alroma79/ai-tutor-public), originally published by Alex Ramazanovich under the MIT License.

The original copyright and MIT License notice are retained in `LICENSE`. This version removes the original multi-role elevator-pitch workflow and implements a single engineering tutor with a new teaching prompt and simplified session handling.

## License

MIT License. See `LICENSE`.
