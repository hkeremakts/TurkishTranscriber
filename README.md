# Turkish Transcriber

A Flask-based web application that converts audio and video files to transcribed Turkish text. The application uses OpenAI's Whisper model for transcription and GPT-4o-mini for grammar and spelling correction.

## Features

- **Multi-format Support**: Upload video files (MP4, AVI, MOV, MPEG, OGV) or audio files and convert them to text
- **Turkish Language Optimization**: Specialized transcription for Turkish language using Whisper-1 model
- **Automatic Grammar Correction**: Uses GPT-4o-mini to correct spelling and grammar errors in the transcribed text
- **Smart Chunk Processing**: Automatically divides long audio files (>10 minutes) into smaller chunks for optimal transcription
- **Web Interface**: User-friendly Flask-based web application for easy file uploading
- **Text Export**: Download transcribed and corrected text as a file

## Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Steps

1. Clone the repository:
```bash
git clone <repository-url>
cd TurkishTranscriber
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

3. Set your OpenAI API key in `app.py`:
```python
api_key = "your-openai-api-key"
```

**Note**: For production use, consider storing the API key in environment variables instead of hardcoding it.

## Usage

1. Start the application:
```bash
python run_app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Upload an audio or video file through the web interface

4. Wait for the transcription and correction process to complete

5. Download the corrected transcribed text

## Project Structure

```
TurkishTranscriber/
├── app.py                  # Main Flask application
├── run_app.py              # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # Project documentation
├── static/
│   └── style.css          # CSS styling
├── templates/
│   └── index.html         # Web interface
├── uploads/               # Temporary upload folder
├── text_files/            # Output text files
└── __pycache__/           # Python cache
```

## API Endpoints

### GET `/`
Returns the main web interface.

**Response**: HTML page with file upload form

### POST `/upload`
Handles file upload and transcription process.

**Parameters**:
- `file` (required): The audio or video file to transcribe

**Response**:
```json
{
  "file_url": "/download"
}
```

### GET `/download`
Downloads the most recently transcribed text file.

**Response**: Text file (transcribed_text.txt)

## How It Works

1. **File Processing**: 
   - Accepts various audio and video formats
   - Converts video files to MP3 audio format

2. **Audio Segmentation**:
   - Splits audio into 10-minute chunks
   - Processes each chunk separately for better accuracy

3. **Transcription**:
   - Uses OpenAI's Whisper-1 model
   - Optimized for Turkish language transcription
   - Processes each audio chunk

4. **Correction**:
   - Uses GPT-4o-mini to correct the transcribed text
   - Removes filler words and hesitation sounds
   - Preserves word order while fixing spelling and grammar
   - Special handling for technical terms (e.g., "OSTİM")

5. **Output**:
   - Combines all chunks into a single corrected text
   - Makes the text available for download

## Supported File Formats

**Audio**: MP3, WAV, M4A, FLAC, OGG, and more

**Video**: MP4, AVI, MOV, MPEG, OGV

## Configuration

Key settings in `app.py`:

- `ten_minutes`: Chunk duration for audio splitting (default: 10 minutes)
- `max_tokens`: Maximum tokens for GPT correction (1.5x text length)
- `temperature`: GPT temperature for correction (default: 0.3 for deterministic results)

## Performance

Processing time depends on:
- Audio/video file size
- Total duration
- OpenAI API response times

Example: A 30-minute audio file typically takes 3-5 minutes to process.

## Requirements

See `requirements.txt` for complete dependency list.

Main dependencies:
- Flask: Web framework
- moviepy: Video/audio processing
- openai: OpenAI API client

## License

This project is provided as-is for personal and educational use.

## Support

For issues or questions, please check the documentation or create an issue in the repository.

---

**Note**: The code in this project was written entirely by hand. The README documentation was written by AI.
