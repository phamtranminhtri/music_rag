1. Create `venv` environment:

```bash
sudo apt update && sudo apt install -y ffmpeg portaudio19-dev
```

```bash
python3 -m venv .venv
source ./.venv/bin/activate
```

2. Install packages
```bash
pip install -r requirements.txt
```

3. Run the Flask app

```bash
python app.py
``` 