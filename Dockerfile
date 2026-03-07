FROM python:3.12

RUN apt-get update && apt-get install -y \
    ffmpeg \
    portaudio19-dev

WORKDIR /app

# Copy directories and preserve their folder structure
COPY chroma_langchain_db/ ./chroma_langchain_db/
COPY templates/ ./templates/

# Copy individual files
COPY app.py requirements.txt ./

RUN pip install -r requirements.txt

# hard coded key for quick demo
ENV GOOGLE_API_KEY=AIzaSyCFKshjOy7HORcqDVTZ-qEWWoUJdhamHUk

ENTRYPOINT [ "python", "app.py" ]

