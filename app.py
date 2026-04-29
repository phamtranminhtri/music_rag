import os
import tempfile
import speech_recognition as sr
from pydub import AudioSegment
from flask import Flask, render_template, request, jsonify, session
import getpass
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.tools import DuckDuckGoSearchResults
from langchain_community.document_loaders import WebBaseLoader
import uuid
from gtts import gTTS
from flask import Response
from langdetect import detect

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Setup API keys
if not os.getenv("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = getpass.getpass("Enter API key for Google Gemini: ")
else:
    print("API key already set!")

# Chat model
model = init_chat_model("google_genai:gemini-2.5-flash")

# Embeddings model
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

# Load vector store
vector_store = Chroma(
    collection_name="example_collection",
    embedding_function=embeddings,
    persist_directory="./chroma_langchain_db",
)

print("Vector store loaded from chroma_langchain_db")

# Setup web search
search = DuckDuckGoSearchResults()

# Define tools
@tool()
def web_search(query: str) -> str:
    """Search the web for information.

    Args:
        query: Search terms to look for
    """
    result = search.invoke(query)
    return result


@tool(response_format="content_and_artifact")
def web_loader(url: str):
    """Load all text from a HTML webpage.

    Args:
        url: The URL of web page to load
    """
    try:
        loader = WebBaseLoader(url)
        retrieved_docs = loader.load()
        serialized = "\n\n".join(
            (f"Source: {doc.metadata}\nContent: {doc.page_content}")
            for doc in retrieved_docs
        )
        return serialized, retrieved_docs
    except Exception as e:
        error_msg = f"Error loading content from {url}: {str(e)}. Skipping this source."
        return error_msg, []


@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve information to help answer a query.

    Args:
        query: The query for similarity search from vector store
    """
    retrieved_docs = vector_store.similarity_search(query, k=10)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\nContent: {doc.page_content}")
        for doc in retrieved_docs
    )
    return serialized, retrieved_docs


# Construct agent
tools = [retrieve_context, web_search, web_loader]
prompt = (
    "Use the tools to help answer user queries about Music. "
    "You have access 3 tools. "
    "Tool 1, `retrieve_context` retrieves relevant information using RAG (Wikipedia entries in English about Music). "
    "Tool 2, `web_search` retrieves URL, Snippet, Title web search result. "
    "Tool 3, `web_loader` retrieves all text from a HTML webpage. "
    "For basic, classic query about music, use tool 1 (RAG). "
    "For query that need new, up to date info, or if tool 1 did not provide relevant info, use tool 2 and 3 (Web). "
    "Do not answer questions unrelated to Music. "
    "It is currently January 2026."
)
agent = create_agent(model, tools, system_prompt=prompt, checkpointer=InMemorySaver())

@app.route('/')
def index():
    # Generate new session ID on each page load (resets chat)
    session['thread_id'] = str(uuid.uuid4())
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '')
    thread_id = session.get('thread_id', str(uuid.uuid4()))
    
    try:
        # Stream agent response
        stream = agent.stream(
            {"messages": [{"role": "user", "content": user_message}]},
            {"configurable": {"thread_id": thread_id}},
            stream_mode="values",
        )
        
        # Get the last message which contains the final response
        stream_list = list(stream)
        bot_response = stream_list[-1]["messages"][-1].text
        
        return jsonify({"response": bot_response})
    except Exception as e:
        return jsonify({"response": f"Sorry, an error occurred: {str(e)}"}), 500

@app.route('/stt', methods=['POST'])
def stt():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    # Create temporary files
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as temp_webm:
        audio_file.save(temp_webm.name)
        webm_path = temp_webm.name
    
    wav_path = webm_path.replace(".webm", ".wav")

    try:
        # Convert webm to wav (since pydub uses ffmpeg, ensure it is installed)
        audio = AudioSegment.from_file(webm_path)
        audio.export(wav_path, format="wav")

        # Initialize recognizer
        recognizer = sr.Recognizer()

        # Process audio file
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            # Recognize speech using Google Speech Recognition
            text = recognizer.recognize_google(audio_data)
            return jsonify({'text': text})

    except sr.UnknownValueError:
        return jsonify({'error': 'Google Speech Recognition could not understand audio'}), 400
    except sr.RequestError as e:
        return jsonify({'error': f'Could not request results from Google Speech Recognition service; {e}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        # Cleanup
        if os.path.exists(webm_path):
            os.remove(webm_path)
        if os.path.exists(wav_path):
            os.remove(wav_path)

@app.route('/tts', methods=['POST'])
def tts(): 
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided"}), 400

    try:
        try:
            lang = detect(text)
        except:
            lang = "en"

        if lang not in ["en", "vi", "fr", "de", "es", "ja", "ko", "zh-cn"]:
            lang = "en"

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_audio:
            tts = gTTS(text=text, lang=lang)
            tts.save(temp_audio.name)
            audio_path = temp_audio.name

        with open(audio_path, "rb") as f:
            audio_bytes = f.read()

        return Response(audio_bytes, mimetype="audio/mpeg")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if os.path.exists(audio_path):
            os.remove(audio_path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
