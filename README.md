# Simple Rule-Based Chatbot

A beginner-friendly Python rule-based chatbot built with **functions**, **`if-elif-else`**, **`while` loop**, and **input/output**, with both a terminal mode and a lightweight web interface.

## Project Files
- `chatbot.py` — Core chatbot logic (`get_response`) and terminal loop (`run_chatbot`)
- `web_chatbot.py` — Built-in Python HTTP web server (`/` chat page, `POST /chat`, `GET /health`)
- `test_chatbot.py` — Unit tests for both CLI and web server
- `Procfile` & `requirements.txt` — Ready for simple cloud deployment (no extra packages needed)

## Run Locally

### Web Browser UI
```bash
python web_chatbot.py
```
Then open `http://localhost:8000` in your browser.

### Terminal (CLI)
```bash
python chatbot.py
```

### Run Tests
```bash
python -m unittest -v test_chatbot.py
```

## Deploy Online (Free, ~2 Minutes on Render)
1. Push this folder to a GitHub repository.
2. Create a free **Web Service** on [Render](https://render.com) connected to your repo.
3. Set:
   - **Runtime**: Python 3
   - **Build Command**: *(leave blank or `pip install -r requirements.txt`)*
   - **Start Command**: `python web_chatbot.py`
4. Deploy — Render sets `PORT` automatically and your chatbot will be live at your `.onrender.com` URL.
