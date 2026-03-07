# RAG chatbot about Music

* **Live demo:** [Huggingface Space](https://huggingface.co/spaces/phamtranminhtri/music-rag-chatbot)

* **Report:** [LaTeX Report](https://github.com/phamtranminhtri/rag_project_report/blob/main/main_en.pdf)

> *Warning*: The live demo use a free Gemini API key for demonstration purpose only. The rate limit (for Gemini 2.5 Flash) is 5 requests per minute, and 20 requests per day, so it's easy to run out of quota for the day. 

## Overview

This is a project at HCMUT by 3 students. We built an chatbot that can answer questions about music (such as "Top 5 popular songs of 2025", or "What are the differences between Eastern and Western music?"). In this project, we:

* Extracted 100 Wikipedia articles about music, and use Gemini's embedding model to turn them into vectors and stored in a Chroma database.
* Built an AI chatbot agent with LangChain, using Gemini Flash 2.5 as the LLM and 2 tools: RAG (with 100 Wiki music article), and Web Search, to answer user's query correctly.
* Add extra functionalites: Text-to-speech and Speech-to-text, using existing Python library and external API.
* Used the Flask framework to create a minimal web app with UI for access from browser.

Read more about the project in the report linked above.

## How to run

### How to run locally

1. Install dependency 

    ```bash
    sudo apt update && sudo apt install -y ffmpeg portaudio19-dev
    ```

2. Create `venv` environment:

    ```bash
    python3 -m venv .venv
    source ./.venv/bin/activate
    ```

3. Install packages
    ```bash
    pip install -r requirements.txt
    ```

4. Run the Flask app

    ```bash
    python app.py
    ```

5. Go to [Google AI Studio](https://aistudio.google.com/) and get an API key, then paste it into the terminal.

6. Access http://127.0.0.1:5000/

### How to run with Docker

1. Install Docker Desktop 

2. Go to [Google AI Studio](https://aistudio.google.com/) and get an API key, then paste it into the `Dockerfile`, replacing the existing environment key with your own.

3. Build the image
    ```bash
    docker build -t music-rag .
    ```

4. Run the Flask app

    ```bash
    docker run -p 5000:5000 music-rag
    ```

5. Access http://127.0.0.1:5000/