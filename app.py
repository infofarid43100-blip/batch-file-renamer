from flask import Flask, render_template, request, send_file, jsonify
import io
import os
import zipfile

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/rename", methods=["POST"])
def rename_files():
    files = request.files.getlist("files")
    prefix = request.form.get("prefix", "file").strip() or "file"
    try:
        start = int(request.form.get("start", 1))
        digits = int(request.form.get("digits", 3))
    except ValueError:
        return jsonify({"error": "Start number and digits must be numbers."}), 400

    files = [f for f in files if f.filename]
    if not files:
        return jsonify({"error": "Please choose at least one file."}), 400

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for i, f in enumerate(files):
            ext = os.path.splitext(f.filename)[1]
            new_name = f"{prefix}_{start + i:0{digits}d}{ext}"
            z.writestr(new_name, f.read())

    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name="renamed-files.zip",
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)