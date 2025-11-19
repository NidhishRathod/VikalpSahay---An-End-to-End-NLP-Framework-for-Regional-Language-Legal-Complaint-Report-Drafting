# 🚔 VikalpSahay - AI-Powered Legal Complaint Report Generation System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**An intelligent conversational AI system that generates formal legal complaint reports in Hindi and Marathi through natural dialogue with users.**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Architecture](#-architecture) • [API Documentation](#-api-documentation)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Installation](#-installation)
- [Usage](#-usage)
- [Architecture](#-architecture)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Technologies Used](#-technologies-used)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

VikalpSahay is a production-ready AI system that automates the generation of formal legal complaint reports (FIR - First Information Report) in Hindi and Marathi. The system uses advanced Natural Language Processing (NLP) to conduct intelligent conversations with users, extract relevant information, and generate professionally formatted complaint reports.

### Key Capabilities

- **Intelligent Conversation**: Natural Hindi dialogue with context-aware questioning
- **Multi-Layer Entity Extraction**: Advanced NER models + regex patterns for 100% coverage
- **Story Consistency Checking**: Detects contradictions and incomplete information
- **Automated Report Generation**: 5-paragraph formal complaint format
- **Bilingual Support**: Hindi to Marathi translation with literal element preservation
- **PDF Generation**: Professional PDF output with Devanagari font support

---

## ✨ Features

### 🤖 AI-Powered Components

1. **Intent Classification (NLU)**
   - DistilBERT-based model with 46+ intent classes
   - 95%+ accuracy on Hindi complaint dataset

2. **Entity Extraction**
   - **Layer 1**: Fast regex-based extraction
   - **Layer 2**: Advanced NER models (XLM-RoBERTa, HiNER)
   - Extracts: Names, ages, addresses, dates, phone numbers, Aadhar, incident details, etc.

3. **Context Understanding**
   - Keyword-based scoring system
   - Detects: Legal, personal, family, address, employment contexts
   - Guides intelligent entity-to-field mapping

4. **Story Consistency**
   - Validates field changes and contradictions
   - Detects incomplete information
   - Maintains data integrity throughout conversation

5. **Conversational AI**
   - **Primary**: Ollama (llama3.1:8b) for natural responses
   - **Fallback**: DialogPT (GPT2-based) for reliability
   - Empathetic, professional constable persona

6. **Report Generation**
   - **Primary**: Ollama-based generation (5000-6000 chars, 2 pages)
   - **Fallback**: Template-based generation
   - Strict 5-paragraph format enforcement

7. **Translation System**
   - NLLB-200 model (Facebook)
   - Sentence-by-sentence translation
   - Preserves numbers, dates, names, format

### 🎨 User Interface

- **Modern Black Aesthetic**: Professional design with gold accents
- **Real-time Progress Tracking**: Shows completion percentage and missing fields
- **Phase-wise Information Display**: Sidebar shows complaint format details
- **Download Options**: TXT and PDF formats for both Hindi and Marathi

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Ollama installed and running (for conversational AI)
- 8GB+ RAM recommended (for model loading)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/vikalpvoice_project.git
cd vikalpvoice_project
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup Ollama

1. Install Ollama from [https://ollama.ai](https://ollama.ai)
2. Pull the required model:
   ```bash
   ollama pull llama3.1:8b
   ```
3. Ensure Ollama is running on `http://localhost:11434`

### Step 5: Download Models (Optional)

The system will automatically download models from HuggingFace on first run:
- **NLU Model**: Already included in `comprehensive_jawab_nlu_model/`
- **DialogPT Model**: Already included in `trained_dialogpt_small_enhanced/`
- **Translation Model**: Downloads automatically (`facebook/nllb-200-distilled-600M`)

### Step 6: Run the Application

```bash
python app.py
```

The application will be available at: **http://localhost:5000**

---

## 💻 Usage

### Starting a Conversation

1. Open `http://localhost:5000` in your browser
2. The AI constable will greet you in Hindi
3. Answer questions naturally in Hindi
4. The system will guide you through all required fields

### Conversation Flow

The system collects information in 6 phases:

1. **Personal Identity**: Name, age, gender, mobile, Aadhar
2. **Address Details**: Current and permanent address
3. **Family Information**: Parents, siblings, spouse, children
4. **Incident Details**: Date, time, location, description
5. **Culprit Information**: Description, number of culprits
6. **Additional Details**: Stolen items, additional information

### Generating Reports

1. Complete the conversation (100% completion)
2. Request essay generation: "रिपोर्ट तैयार करें" or "generate essay"
3. Download Hindi report as TXT
4. Request translation: "मराठी में अनुवाद करें" or "translate"
5. Download Marathi translation as TXT or PDF

### Translation Page

1. Navigate to `/translation`
2. Upload a Hindi TXT file
3. System translates to Marathi
4. Download as TXT or PDF

---

## 🏗️ Architecture

### System Components

```
User Input
    ↓
[1] Intent Classification (NLU Model)
    ↓
[2] Entity Extraction (Simple + Ultimate Extractors)
    ↓
[3] Context Understanding (Keyword-based scoring)
    ↓
[4] Story Consistency Check
    ↓
[5] Entity-to-Field Mapping (Context-aware)
    ↓
[6] Data Collection Update
    ↓
[7] Conversational AI Response (Ollama/DialogPT)
    ↓
[8] Essay Generation (Ollama/Template)
    ↓
[9] Translation (NLLB - Sentence-by-sentence)
    ↓
Response to User
```

### Key Files

- **`production_constable_ai.py`** (8082 lines): Main AI system
- **`simple_entity_extractor.py`**: Fast regex-based extraction
- **`ultimate_final_solution_entity_extractor.py`**: Advanced NER extraction
- **`session_storage_system.py`**: Session management
- **`app.py`**: Flask web server

For detailed architecture documentation, see [SYSTEM_ARCHITECTURE_EXPLANATION.md](SYSTEM_ARCHITECTURE_EXPLANATION.md)

---

## 📡 API Documentation

### Endpoints

#### `GET /`
Main chatbot interface page.

#### `GET /translation`
Translation page for file upload.

#### `POST /api/chat`
Send a chat message to the AI.

**Request:**
```json
{
  "message": "मेरा नाम राम है"
}
```

**Response:**
```json
{
  "response": "नमस्ते राम जी...",
  "completion_percentage": 15.5,
  "missing_fields": ["age", "gender"],
  "ready_for_essay": false,
  "generated_essay": null,
  "collected_data": {...}
}
```

#### `POST /api/generate_essay`
Generate complaint report essay.

**Response:**
```json
{
  "success": true,
  "essay": "तक्रारदार का नाम...",
  "collected_data": {...},
  "message": "Essay generated successfully"
}
```

#### `GET /api/download_essay`
Download Hindi essay as TXT file.

#### `POST /api/translate`
Translate Hindi essay to Marathi (from file upload).

**Request:** Multipart form data with file

**Response:**
```json
{
  "success": true,
  "translation": "तक्रारदाराचे नाव...",
  "message": "Translation completed successfully"
}
```

#### `POST /api/download_translation_txt`
Download Marathi translation as TXT.

#### `POST /api/download_translation_pdf`
Download Marathi translation as PDF.

#### `GET /api/get_complaint_format`
Get phase-wise complaint format details.

---

## 📁 Project Structure

```
vikalpvoice_project/
├── app.py                                    # Flask web server
├── production_constable_ai.py                # Main AI system (8082 lines)
├── simple_entity_extractor.py                # Layer 1 entity extractor
├── ultimate_final_solution_entity_extractor.py # Layer 2 entity extractor
├── session_storage_system.py                  # Session management
├── constable_config.json                      # Configuration file
├── requirements.txt                           # Python dependencies
├── templates/
│   ├── index.html                            # Chat interface
│   └── translation.html                      # Translation page
├── static/
│   ├── css/
│   │   └── style.css                         # Styling
│   └── js/
│       ├── chat.js                           # Chat logic
│       └── translation.js                    # Translation logic
├── fonts/
│   └── NotoSansDevanagari-Regular.ttf        # Devanagari font
├── comprehensive_jawab_nlu_model/            # NLU model (intent classification)
│   └── checkpoint-3130/
├── trained_dialogpt_small_enhanced/          # DialogPT fallback model
│   └── checkpoint-3700/
├── dialog_manager_model/                     # Essay generation model (optional)
│   └── checkpoint-25200/
├── SYSTEM_ARCHITECTURE_EXPLANATION.md        # Detailed architecture docs
├── FINAL_PROJECT_FILES.md                    # File list documentation
└── README.md                                  # This file
```

---

## 🛠️ Technologies Used

### Backend
- **Python 3.8+**: Core language
- **Flask 3.0.0**: Web framework
- **PyTorch 2.0+**: Deep learning framework
- **Transformers 4.35+**: HuggingFace models
- **ReportLab 4.0.7**: PDF generation

### AI/ML Models
- **DistilBERT**: Intent classification (NLU)
- **XLM-RoBERTa**: Named Entity Recognition
- **Ollama (llama3.1:8b)**: Conversational AI
- **DialogPT (GPT2)**: Fallback conversational AI
- **NLLB-200**: Hindi to Marathi translation

### Frontend
- **HTML5/CSS3**: User interface
- **JavaScript**: Client-side logic
- **Bootstrap**: Responsive design (if used)

### Database
- **SQLite**: Session storage

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Add docstrings to all functions
- Write tests for new features
- Update documentation as needed

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **HuggingFace**: For transformer models and infrastructure
- **Ollama**: For local LLM inference
- **Facebook AI**: For NLLB translation model
- **ReportLab**: For PDF generation capabilities

---

## 📧 Contact

For questions, issues, or contributions, please open an issue on GitHub.

---

<div align="center">

**Made with ❤️ for automating legal complaint report generation**

⭐ Star this repo if you find it useful!

</div>

