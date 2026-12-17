# Image Analyzer

Upload a photo and get a detailed report from a vision model running locally with Ollama.

## What it reports
- Subjects (people, animals, plants, flowers) and objects
- Background, composition, photographic style, lighting, camera view
- Colours, mood, readable text and minor details
- File size, format and camera data (EXIF), without GPS location

**Stack:** React + Vite, Python + FastAPI, Ollama

**Flow:** photo → React → FastAPI `/api/analyze` → Ollama → report

## Requirements
- Python 3.10+
- Node.js 20.19+ or 22.12+
- [Ollama](https://ollama.com)

## Setup

1. Download the model:

       ollama pull gemma4

2. Start the backend:

       cd backend
       python -m venv venv
       source venv/bin/activate      # Windows: venv\Scripts\activate
       pip install -r requirements.txt
       uvicorn main:app --reload

3. In a second terminal, start the frontend from the project folder:

       cd frontend
       npm install
       npm run dev

4. Open http://localhost:5173 and choose a JPG, PNG or WEBP photo (up to 15 MB).

## Settings
Set these environment variables before starting the backend:

| Variable | Default | Purpose |
|---|---|---|
| `VISION_MODEL` | `gemma4` | Any Ollama model that accepts images |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Where Ollama is running |

## Project structure

    backend/    main.py, requirements.txt
    frontend/   index.html, vite.config.js, src/

## Troubleshooting
- **Model not found:** run `ollama pull gemma4`.
- **Can't reach the Python server:** check that `uvicorn` is still running on port 8000.
- **Slow or out of memory:** pull a smaller model and set `VISION_MODEL` to it.
- **Incomplete answer:** try again, or raise `num_ctx` in `backend/main.py`.

## Limitations
The model can miss tiny details or describe things that aren't there. Check anything important.
