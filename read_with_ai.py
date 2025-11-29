
# app.py
from flask import Flask, request, jsonify, send_file, render_template
from PyPDF2 import PdfReader
from gtts import gTTS
import google.generativeai as genai
import os, uuid, tempfile, logging

# NEW import for CORS
from flask_cors import CORS

app = Flask(__name__)
UPLOAD_FOLDER = tempfile.gettempdir()
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# allow cross-origin requests during dev (safe for local testing)
CORS(app)  # you can scope this later if you want to restrict origins

# configure your key (consider env var in production)
genai.configure(api_key="AIzaSyCa8qdIbwY2Pjo6tPr5TP4rPS50OoMeyfs")
model = genai.GenerativeModel("gemini-2.5-flash")
print("Gemini model loaded successfully!")

logging.basicConfig(level=logging.INFO)

def simplify_text(text, level=None):
    """
    Simplify according to level:
     - level '1' => very simple, short sentences, common words, break long sentences into bullets.
     - level '2' => moderate simplification, short clear sentences, simple vocabulary.
     - level '3' => light simplification, keep somewhat longer words but clarify meaning.
    """
    text = text.strip()
    if not text:
        return "No readable text found in input."
    if len(text.split()) < 5:
        return text

    # Level-specific instruction fragments
    if str(level) == '1':
        instruction = (
        "You are a patient reading assistant for a beginner reader (Level 1). "
        "Simplify the text into VERY short sentences, using only simple words. "
        "Break every idea into a separate bullet point. "
        "PUT EACH BULLET POINT ON A NEW LINE. "
        "Use this exact format:\n"
        "- sentence 1\n- sentence 2\n- sentence 3\n"
        "Do NOT combine bullets into a paragraph. "
        "Do NOT add new facts. "
        "Return ONLY the simplified bullet list."
    )

    elif str(level) == '2':
        instruction = (
            "You are a reading assistant for an intermediate reader (Level 2). "
            "Simplify the text using short clear sentences, use common vocabulary, "
            "and keep meaning intact. Use examples if helpful but do not add new facts. "
            "Prefer 10–16 word sentences; keep the text friendly and direct."
        )
    elif str(level) == '3':
        instruction = (
            "You are a reading assistant for an advanced reader (Level 3). "
            "Make the text clear and easy-to-follow but allow some longer words and more complex sentences. "
            "Explain any difficult word in a parenthesis or a short phrase. Keep original meaning and tone."
        )
    else:
        instruction = (
            "You are a reading assistant. Simplify the text while keeping meaning, using short clear sentences and common words. "
            "Do not add extra facts."
        )

    prompt = f"{instruction}\n\nOriginal text:\n{text}\n\nSimplified version:"
    try:
        response = model.generate_content(prompt)
        simplified = response.text.strip() if getattr(response, "text", None) else None

# Post-process Level 1 output so each bullet is on its own line
        if str(level) == '1' and simplified:
            import re
            s = simplified.strip()

    # If the model used dashes but kept them inline ("- a. - b."), convert any dash separators into new-line bullets
            s = re.sub(r'\s*[-–—]\s*', '\n- ', s)

    # If there are no dashes (single paragraph), split into sentences and make each a bullet
            if '\n' not in s:
                parts = re.split(r'(?<=[.!?])\s+', s)
                bullets = []
                for p in parts:
                    p = p.strip()
                    if not p:
                        continue
            # ensure sentence ends with punctuation
                    if not re.search(r'[.!?]$', p):
                        p = p + '.'
            # remove leading dash/number if model already added one accidentally
                    p = re.sub(r'^[-\d\.\)\s]+', '', p).strip()
                    bullets.append('- ' + p)
                s = '\n'.join(bullets)

    # Normalize multiple newlines and trim
            s = re.sub(r'\n+', '\n', s).strip()

    # Ensure every line starts with "- "
            lines = [ln.strip() for ln in s.split('\n') if ln.strip()]
            lines = [ln if ln.startswith('-') else '- ' + ln for ln in lines]
            simplified = '\n'.join(lines)

        return simplified or "Unable to simplify text."

    except Exception as e:
        logging.exception("Simplification error:")
        return "Unable to simplify due to Gemini API issue."

# page routes (serve the HTML pages from templates/)
@app.route("/")
def root():
    # show dashboard by default
    return render_template("placement.html")

@app.route("/index.html")
def index_page():
    return render_template("index.html")

@app.route("/placement.html")
def placement_page():
    return render_template("placement.html")

@app.route("/dashboard")
def home_page():
    return render_template("final.html")


# existing API route
@app.route("/simplify", methods=["POST"])
def simplify_endpoint():
    try:
        text = ""
        level = None

        # JSON body (text + optional level)
        if request.is_json:
            data = request.get_json(force=True)
            text = data.get("text", "").strip()
            level = data.get("level", None)

        # Form upload (file + optional level)
        elif "file" in request.files:
            # level may be in form fields
            level = request.form.get("level", None)
            file = request.files["file"]
            if file.filename.endswith(".pdf"):
                pdf_path = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4().hex}.pdf")
                file.save(pdf_path)
                reader = PdfReader(pdf_path)
                pdf_text = ""
                for page_num, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        pdf_text += page_text + " "
                    else:
                        app.logger.info(f"Page {page_num+1} had no extractable text.")
                text = pdf_text.strip()
            else:
                return jsonify({"error": "Only PDF files are supported"}), 400

        if not text:
            return jsonify({"error": "No text provided or PDF empty"}), 400

        app.logger.info(f"Extracted text length: {len(text)} characters; level={level}")

        simplified = simplify_text(text, level)

        # convert simplified to audio
        audio_filename = f"simplified_{uuid.uuid4().hex[:8]}.mp3"
        audio_path = os.path.join(UPLOAD_FOLDER, audio_filename)
        try:
            tts = gTTS(simplified)
            tts.save(audio_path)
        except Exception as e:
            app.logger.exception("TTS error:")
            # still return text even if TTS fails
            return jsonify({"simplified_text": simplified, "audio_file": None})

        return jsonify({
            "simplified_text": simplified,
            "audio_file": f"/audio/{audio_filename}"
        })

    except Exception as e:
        app.logger.exception("Server Error:")
        return jsonify({"error": str(e)}), 500


@app.route("/audio/<filename>")
def serve_audio(filename):
    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        return send_file(path, mimetype="audio/mpeg")
    return jsonify({"error": "File not found"}), 404

if __name__ == "__main__":
    # run on port 5000 (frontend served from Flask)
    app.run(host="0.0.0.0", port=5000, debug=True)
