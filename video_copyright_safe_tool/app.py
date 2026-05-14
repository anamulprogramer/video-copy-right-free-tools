import os
import uuid
import subprocess
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
MUSIC_DIR = os.path.join(BASE_DIR, "assets", "music")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MUSIC_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

ALLOWED_VIDEO = {"mp4", "mov", "mkv", "avi", "webm"}
ALLOWED_AUDIO = {"mp3", "wav", "aac", "m4a", "ogg"}

def ext(filename):
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""

def allowed(filename, allowed_set):
    return ext(filename) in allowed_set

def run_ffmpeg(cmd):
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1500:])
    return result

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        video = request.files.get("video")
        custom_audio = request.files.get("audio")
        action = request.form.get("action", "mute")
        watermark = request.form.get("watermark", "").strip()
        position = request.form.get("position", "top-right")

        if not video or video.filename == "":
            flash("Please upload a video file.")
            return redirect(url_for("index"))

        if not allowed(video.filename, ALLOWED_VIDEO):
            flash("Unsupported video format. Use MP4, MOV, MKV, AVI, or WEBM.")
            return redirect(url_for("index"))

        job_id = str(uuid.uuid4())[:8]
        input_name = secure_filename(video.filename)
        input_path = os.path.join(UPLOAD_DIR, f"{job_id}_{input_name}")
        video.save(input_path)

        audio_path = None
        if custom_audio and custom_audio.filename:
            if not allowed(custom_audio.filename, ALLOWED_AUDIO):
                flash("Unsupported audio format. Use MP3, WAV, AAC, M4A, or OGG.")
                return redirect(url_for("index"))
            audio_name = secure_filename(custom_audio.filename)
            audio_path = os.path.join(UPLOAD_DIR, f"{job_id}_{audio_name}")
            custom_audio.save(audio_path)

        output_path = os.path.join(OUTPUT_DIR, f"safe_video_{job_id}.mp4")

        try:
            # Step 1: remove/mute original audio or replace with uploaded safe audio
            temp_path = os.path.join(OUTPUT_DIR, f"temp_{job_id}.mp4")

            if action == "mute":
                cmd = [
                    "ffmpeg", "-y", "-i", input_path,
                    "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    temp_path
                ]
            elif action == "replace":
                if not audio_path:
                    flash("Please upload your own royalty-free audio to replace original audio.")
                    return redirect(url_for("index"))
                cmd = [
                    "ffmpeg", "-y",
                    "-i", input_path,
                    "-i", audio_path,
                    "-map", "0:v:0",
                    "-map", "1:a:0",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-c:a", "aac", "-shortest",
                    temp_path
                ]
            else:
                flash("Invalid action.")
                return redirect(url_for("index"))

            run_ffmpeg(cmd)

            # Step 2: add optional watermark/text, useful for transforming/branding
            if watermark:
                # Escape special chars for ffmpeg drawtext
                safe_text = watermark.replace(":", "\\:").replace("'", "\\'")
                pos_map = {
                    "top-left": "x=20:y=20",
                    "top-right": "x=w-tw-20:y=20",
                    "bottom-left": "x=20:y=h-th-20",
                    "bottom-right": "x=w-tw-20:y=h-th-20",
                    "center": "x=(w-tw)/2:y=(h-th)/2",
                }
                xy = pos_map.get(position, "x=w-tw-20:y=20")
                vf = f"drawtext=text='{safe_text}':fontcolor=white:fontsize=30:box=1:boxcolor=black@0.45:boxborderw=10:{xy}"
                cmd2 = [
                    "ffmpeg", "-y", "-i", temp_path,
                    "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-c:a", "copy",
                    output_path
                ]
                run_ffmpeg(cmd2)
                os.remove(temp_path)
            else:
                os.rename(temp_path, output_path)

            return render_template(
                "index.html",
                result=True,
                download_name=os.path.basename(output_path),
                notes=[
                    "Original audio removed/replaced successfully.",
                    "Always use your own footage, licensed clips, CC0/public domain assets, or content you have permission to use.",
                    "This tool reduces copyright risk but cannot guarantee a platform will mark it copyright-free."
                ]
            )

        except Exception as e:
            flash("Processing failed. Make sure FFmpeg is installed. Error: " + str(e))
            return redirect(url_for("index"))

    return render_template("index.html", result=False)

@app.route("/download/<filename>")
def download(filename):
    path = os.path.join(OUTPUT_DIR, secure_filename(filename))
    if not os.path.exists(path):
        flash("File not found.")
        return redirect(url_for("index"))
    return send_file(path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
