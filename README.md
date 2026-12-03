# Agent Atelier: CrewAI Researcher → Writer → Reviewer

A sequential multi-agent workflow using **CrewAI**, a **local Ollama model**, and a **Streamlit** UI.

| Agent | Task output | Receives |
|---|---|---|
| Evidence Researcher | Evidence brief (findings, sources, uncertainty labels) | topic + web search results |
| Technical Writer | Structured Markdown report | researcher's brief |
| Critical Reviewer | Refined final report | brief **and** draft |

## Setup
```bash
ollama pull llama3.2:3b          # or any model you prefer
ollama serve                      # if not already running
pip install -r requirements.txt
cp .env.example .env              # edit OLLAMA_MODEL if needed
streamlit run app.py
```

## Error handling
- Empty topic → warning, no model call.
- Ollama not running / model not pulled → clear message with the fix command.
- Web search unavailable → the brief is labelled unverified instead of crashing.

## Notes
- Very small models (e.g. `gemma3:1b`) produce weak reviews and may truncate output;
  `llama3.2:3b`, `gemma3:4b` or larger are recommended.
- Ollama's default context window is small and can truncate the Reviewer's input
  (brief + draft). Start Ollama with a larger one:
  - Windows (PowerShell): `$env:OLLAMA_CONTEXT_LENGTH=8192; ollama serve`
  - macOS/Linux: `OLLAMA_CONTEXT_LENGTH=8192 ollama serve`
