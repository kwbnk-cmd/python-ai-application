# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py

# Run on a specific port
streamlit run app.py --server.port 8502
```

## Architecture

This is a single-file Streamlit app (`app.py`). All UI, routing, and Gemini API logic live in one file — no separate modules.

**Execution flow:**
1. `load_dotenv()` runs at module load to pick up `GEMINI_API_KEY` from `.env`
2. Sidebar renders unconditionally on every rerun: API key input, model selector, and tool radio
3. The `tool` variable (a short string like `"blog"`, `"email"`, etc.) drives an `if/elif` chain that renders the active tool's UI
4. On button click, a prompt string is assembled inline and passed to `stream_content()`, which calls `model.generate_content(..., stream=True)` and yields chunks — consumed by `st.write_stream()`

**Key helpers** (`app.py:65–84`):
- `get_model()` — configures `genai` with the sidebar API key and returns a `GenerativeModel`; calls `st.stop()` if the key is missing
- `stream_content(prompt)` — generator that wraps `get_model()` and yields text chunks; errors are yielded as inline strings
- `save_button(data, filename)` — renders a `st.download_button` for saving output as `.txt`

**Adding a new tool:**
1. Add an entry to the `TOOLS` dict in the sidebar section (`app.py:46–52`)
2. Add an `elif tool == "<id>":` block at the bottom of the file following the same pattern as existing tools: render inputs → assemble prompt string → call `st.write_stream(stream_content(prompt))` → call `save_button()`

## API Key

Read from `GEMINI_API_KEY` env var (via `.env`) or entered directly in the sidebar at runtime. The sidebar input always takes precedence because `get_model()` reads the `api_key` variable captured from the sidebar widget, not the env var directly.

## Models

Default model is `gemini-2.5-flash`. The sidebar offers `gemini-2.5-flash`, `gemini-2.0-flash`, and `gemini-1.5-pro`. To add newer models, extend the list in the `st.selectbox` call at `app.py:37`.
