# Hindi Customer Support Bot

A simple Streamlit chatbot that uses Groq through LangChain and responds strictly in Hindi.

## Files

- `main.py` - the Streamlit app
- `requirements.txt` - Python dependencies

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run main.py
```

## Notes

- Enter your Groq API key in the Streamlit sidebar when the app starts.
- The bot is configured to answer in Hindi using Devanagari script.
