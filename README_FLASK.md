# Production Constable AI - Flask Frontend

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## Features

### Main Chatbot Interface (`/`)
- **Landing Page**: Hindi greeting and chatbot interface
- **Sidebar**: Shows complaint format details phase-wise
- **Chat Interface**: Turn-by-turn conversation with the AI
- **Progress Tracking**: Shows completion percentage and missing fields
- **Essay Generation**: Automatically generates essay when ready
- **Download**: Download Hindi essay as TXT file

### Translation Engine (`/translation`)
- **File Upload**: Upload Hindi TXT file
- **Translation**: Converts Hindi to Marathi
- **Downloads**: Download translation as TXT or PDF

## File Structure

```
.
├── app.py                 # Flask application
├── production_constable_ai.py  # Backend AI system
├── templates/
│   ├── index.html        # Main chatbot page
│   └── translation.html  # Translation page
├── static/
│   ├── css/
│   │   └── style.css     # Black aesthetic styling
│   └── js/
│       ├── chat.js       # Chat functionality
│       └── translation.js # Translation functionality
├── uploads/              # Uploaded files
└── downloads/            # Generated files

```

## API Endpoints

- `GET /` - Main chatbot page
- `GET /translation` - Translation page
- `POST /api/chat` - Send chat message
- `POST /api/generate_essay` - Generate complaint report
- `GET /api/download_essay` - Download Hindi essay (TXT)
- `POST /api/translate` - Translate Hindi to Marathi
- `POST /api/download_translation_txt` - Download Marathi translation (TXT)
- `POST /api/download_translation_pdf` - Download Marathi translation (PDF)
- `GET /api/get_complaint_format` - Get phase-wise complaint format

## Design

- **Color Scheme**: Black aesthetic with gold accents
- **Typography**: Clean, formal design
- **Responsive**: Works on desktop and mobile
- **Language**: Fully in Hindi for user interface

## Notes

- The essay generation follows strict 5-paragraph format with right-aligned signature
- All files are saved with timestamps
- Session-based conversation state management
- Real-time progress tracking





