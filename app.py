from flask import Flask, render_template, request, jsonify, send_file
from utils import split_to_slides, generate_pptx_bytesio, slide_image_url
from io import BytesIO

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/preview", methods=["POST"])
def preview():
    """
    يعيد JSON فيه شرائح: [{title, body, image_url}, ...]
    يستخدم نفس منطق التقسيم اللى هيستخدمه PPTX
    """
    data = request.json or {}
    text = data.get("text", "")
    slides = split_to_slides(text)
    result = []
    for s in slides:
        title = s.strip()
        if len(title) > 40:
            title = title[:40].rsplit(' ', 1)[0] + "..."
        image = slide_image_url(s)
        result.append({"title": title, "body": s, "image_url": image})
    return jsonify({"slides": result})

@app.route("/export", methods=["POST"])
def export():
    """
    يولد ملف PPTX ويبعه كملف للتحميل (BytesIO)
    """
    text = request.form.get("text", "")
    slides = split_to_slides(text)
    pptx_io = generate_pptx_bytesio(slides)
    pptx_io.seek(0)
    return send_file(
        pptx_io,
        download_name="slides.pptx",
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
