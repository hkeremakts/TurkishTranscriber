from flask import Flask, request, jsonify, render_template, send_file
import os
from moviepy import VideoFileClip,AudioFileClip
import openai
import sys
import time
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_API_KEY"] = api_key

def convert_video_to_mp3(input_file, output_file=None):
    video = VideoFileClip(input_file)
    if output_file is None:
        output_file = os.path.splitext(input_file)[0] + ".mp3"
    video.audio.write_audiofile(output_file)
    video.close()
    if os.path.exists(input_file):
        os.remove(input_file)
    return output_file

def transcribe_audio(ses_path):
    start_time=time.time()
    client = openai.OpenAI()
    with open(ses_path, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
                model="whisper-1", 
                file=audio_file,
                response_format="text",
                language="tr"
        )        
    end_time=time.time()
    print(f"transcription time: {str(end_time-start_time)}")
    return transcription

def correct_text_with_gpt(text):
    start_time=time.time()
    l=len(text)     
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that corrects grammar and spelling errors in Turkish text."},
            {"role": "user", "content": f"""Correct the following Turkish text only for spelling errors, do not change the order of the words. You can remove the filler words or hesitation sounds.
             OSTİM is an industrial organisation in Türkiye and at some parts of the text it can be misspelled thus pay attention to this,
             make as less changes as possible:\n\n{text}"""},
        ],
        max_tokens=int(l*1.5),  # Adjust based on the length of your text
        temperature=0.3,  # Lower temperature for more deterministic corrections
    )
    corrected_text = response.choices[0].message.content.strip()
    end_time=time.time()
    print(f"correction time: {str(end_time-start_time)}")
    return corrected_text

def create_text(ses_path):
    start_time=time.time()
    ext=os.path.splitext(ses_path)[-1]
    exts=[".ogv",".mp4",".mpeg",".avi",".mov"]
    video_path=""
    if ext in exts:
        video_path=ses_path
        ses_path=convert_video_to_mp3(ses_path)
    total_text=""
    audio=AudioFileClip(ses_path)
    duration= audio.duration
    ten_minutes=10*60
    fifteen_minutes=15*60
    file_array=os.path.split(ses_path)
    for i in range((int(duration)//ten_minutes)+1):
        if i==(duration//ten_minutes):
            f=audio.subclipped(ten_minutes*i,duration)
        else:
            f=audio.subclipped(ten_minutes*i,ten_minutes*(i+1))
        pth=os.path.join(file_array[0],str(10*i)+"_"+file_array[1])
        f.write_audiofile(pth, codec="mp3")
        text = transcribe_audio(pth)   
        corrected_text = correct_text_with_gpt(text)
        total_text+=corrected_text
        if os.path.exists(pth):
            os.remove(pth)
    audio.close()
    if os.path.exists(ses_path):
        os.remove(ses_path)
    end_time=time.time()
    print("total time: "+str(end_time-start_time))
    return total_text

base_dir=os.path.split(sys.executable)[0]

TEMPLATES_FOLDER = os.path.join(base_dir, "templates")
STATIC_FOLDER = os.path.join(base_dir, "static")
UPLOAD_FOLDER = os.path.join(base_dir, "uploads")
TEXT_FOLDER = os.path.join(base_dir, "text_files")

os.makedirs(TEMPLATES_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TEXT_FOLDER, exist_ok=True)

app = Flask(__name__, template_folder=TEMPLATES_FOLDER, static_folder=STATIC_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['TEXT_FOLDER'] = TEXT_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)

    try:
        transcribed_text = create_text(file_path)

        text_file_path = os.path.join(app.config['TEXT_FOLDER'], 'transcribed_text.txt')
        with open(text_file_path, 'w', encoding='utf-8') as f:
            f.write(transcribed_text)

        return jsonify({'file_url': '/download'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download')
def download_file():
    text_file_path = os.path.join(app.config['TEXT_FOLDER'], 'transcribed_text.txt')
    return send_file(text_file_path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)