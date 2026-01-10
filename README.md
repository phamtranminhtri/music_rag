## How to run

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
