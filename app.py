from flask import Flask, request, render_template, send_from_directory
import os
import subprocess
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "/home/santhiya08/Video_temporal_error_detection/uploads"
OUTPUT_FOLDER = "/home/santhiya08/Video_temporal_error_detection/outputs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# -------- HOME --------
@app.route("/")
def index():
    return render_template("index.html")


# -------- UPLOAD + PROCESS --------
@app.route("/upload", methods=["POST"])
def upload():

    if "video" not in request.files:
        return "❌ No file uploaded"

    file = request.files["video"]

    if file.filename == "":
        return "❌ Empty filename"

    # 🔥 Secure filename
    filename = secure_filename(file.filename)

    # -------- SAVE INPUT --------
    input_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(input_path)

    print("📥 Uploaded:", input_path)

    # -------- GENERATE NUMBERED OUTPUT --------
    existing_files = sorted([
        f for f in os.listdir(OUTPUT_FOLDER)
        if f.startswith("video") and f.endswith(".mp4")
    ])

    count = len(existing_files) + 1
    output_filename = f"video{count:03d}.mp4"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    print("📦 Output will be:", output_filename)

    # -------- RUN MODEL --------
    try:
        result = subprocess.run(
            ["python", "main.py", input_path, output_path],
            capture_output=True,
            text=True
        )

        # 🔥 Print logs clearly
        print("\n🧠 ===== MODEL STDOUT =====\n")
        print(result.stdout)

        print("\n⚠ ===== MODEL STDERR =====\n")
        print(result.stderr)

    except Exception as e:
        print("❌ Execution failed:", str(e))
        return f"Error running model: {str(e)}"

    # -------- CHECK OUTPUT --------
    if not os.path.exists(output_path):
        print("❌ Output not generated!")

        return f"""
        ❌ Output not generated<br>
        <pre>{result.stderr}</pre>
        """

    print("✅ Output ready:", output_filename)

    return render_template("index.html", output=output_filename)


# -------- SERVE VIDEO --------
@app.route("/outputs/<filename>")
def serve_video(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)


# -------- RUN --------

if __name__ == "__main__":
    # Get the port from the environment variable 'PORT'
    # Default to 10000 if 'PORT' is not set
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)