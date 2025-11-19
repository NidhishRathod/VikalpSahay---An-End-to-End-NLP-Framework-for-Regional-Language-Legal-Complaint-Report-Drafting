from flask import Flask, render_template, request, jsonify, send_file, session
from werkzeug.utils import secure_filename
import os
import json
import logging
from datetime import datetime
from production_constable_ai import ProductionConstableAI
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import re

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('downloads', exist_ok=True)

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global instance of ProductionConstableAI
constable_ai = None

def get_constable_ai():
    """Get or create ProductionConstableAI instance"""
    global constable_ai
    if constable_ai is None:
        logger.info("🚀 Initializing ProductionConstableAI backend...")
        constable_ai = ProductionConstableAI()
        logger.info("✅ Backend initialized successfully")
    return constable_ai

@app.route('/')
def index():
    """Landing page with chatbot interface"""
    return render_template('index.html')

@app.route('/translation')
def translation():
    """Translation page"""
    return render_template('translation.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chatbot messages - processes sequentially"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        # Get or initialize session
        if 'session_id' not in session:
            session['session_id'] = os.urandom(16).hex()
        
        # Get AI instance
        ai = get_constable_ai()
        
        # CRITICAL: Process user input sequentially
        # The backend handles phase-wise questioning automatically
        # It asks for one missing field at a time based on phase order
        response = ai.process_user_input(user_message)
        
        # Get conversation state
        conversation_state = ai.conversation_state
        collected_data = conversation_state.get('collected_data', {})
        completion_percentage = conversation_state.get('completion_percentage', 0)
        missing_fields = conversation_state.get('missing_fields', [])
        ready_for_essay = conversation_state.get('ready_for_essay', False)
        generated_essay = conversation_state.get('generated_essay', None)
        ready_for_translation = conversation_state.get('ready_for_translation', False)
        generated_translation = None
        
        # Check if user requested translation - ONLY generate if user explicitly requests it
        if ai._check_translation_request(user_message) and ready_for_translation and generated_essay:
            # User explicitly requested translation - generate it
            logger.info("🔄 User requested translation - generating now...")
            translation = ai.generate_translation_if_ready()
            if translation:
                generated_translation = translation
                ai.conversation_state['generated_translation'] = translation
                session['generated_translation'] = translation
                logger.info("✅ Translation generated successfully")
        
        # Check if user requested essay generation
        essay_keywords = ['रिपोर्ट तैयार', 'essay', 'generate', 'तैयार कर']
        if any(keyword in user_message.lower() for keyword in essay_keywords) and ready_for_essay:
            # Auto-generate essay if ready
            essay = ai.generate_essay_if_ready()
            if essay:
                generated_essay = essay
                ai.conversation_state['generated_essay'] = essay
                session['generated_essay'] = essay
        
        # If user just wants to get data (for essay download filename)
        if user_message.lower() == 'get_data':
            return jsonify({
                'response': '',
                'completion_percentage': completion_percentage,
                'missing_fields': missing_fields,
                'ready_for_essay': ready_for_essay,
                'generated_essay': generated_essay,
                'collected_data': collected_data
            })
        
        return jsonify({
            'response': response,
            'completion_percentage': completion_percentage,
            'missing_fields': missing_fields,
            'ready_for_essay': ready_for_essay,
            'generated_essay': generated_essay,
            'ready_for_translation': ready_for_translation,
            'generated_translation': generated_translation,
            'collected_data': collected_data
        })
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/generate_essay', methods=['POST'])
def generate_essay():
    """Generate complaint report essay"""
    try:
        ai = get_constable_ai()
        
        # Check if ready for essay generation
        if not ai.conversation_state.get('ready_for_essay', False):
            return jsonify({'error': 'Not ready for essay generation. Please provide all required information.'}), 400
        
        # Generate essay
        essay = ai.generate_essay_if_ready()
        
        if not essay:
            return jsonify({'error': 'Failed to generate essay'}), 500
        
        # Store essay in session
        session['generated_essay'] = essay
        ai.conversation_state['generated_essay'] = essay
        
        # Include collected_data for filename generation
        collected_data = ai.conversation_state.get('collected_data', {})
        
        return jsonify({
            'success': True,
            'essay': essay,
            'collected_data': collected_data,
            'message': 'Essay generated successfully'
        })
    
    except Exception as e:
        logger.error(f"Error generating essay: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/download_essay', methods=['GET'])
def download_essay():
    """Download essay as TXT file with complainant name"""
    try:
        ai = get_constable_ai()
        essay = ai.conversation_state.get('generated_essay') or session.get('generated_essay')
        
        if not essay:
            return jsonify({'error': 'No essay available'}), 404
        
        # Get complainant name for filename
        collected_data = ai.conversation_state.get('collected_data', {})
        first_name = collected_data.get('first_name', 'complaint')
        surname = collected_data.get('surname', '')
        
        # Create filename based on complainant name
        if surname:
            complainant_name = f"{first_name}_{surname}".replace(' ', '_')
        else:
            complainant_name = first_name.replace(' ', '_')
        
        # Clean filename (remove special characters)
        import re
        complainant_name = re.sub(r'[^\w\-_]', '', complainant_name)
        
        filename = f'{complainant_name}_complaint_report.txt'
        
        # Save to downloads folder
        filepath = os.path.join('downloads', filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(essay)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain; charset=utf-8'
        )
    
    except Exception as e:
        logger.error(f"Error downloading essay: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/translate', methods=['POST'])
def translate():
    """Translate Hindi essay to Marathi (from translation page - file upload)"""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read Hindi text from file
        hindi_text = file.read().decode('utf-8')
        
        if not hindi_text or not hindi_text.strip():
            return jsonify({'error': 'File is empty'}), 400
        
        logger.info(f"📄 Translating uploaded Hindi file ({len(hindi_text)} chars)...")
        
        # Get AI instance
        ai = get_constable_ai()
        
        # Set the essay in conversation state and mark as ready for translation
        ai.conversation_state['generated_essay'] = hindi_text
        ai.conversation_state['ready_for_translation'] = True
        
        # Generate translation
        translation = ai.generate_translation_if_ready()
        
        if not translation:
            return jsonify({'error': 'Translation failed'}), 500
        
        # Store translation for download
        ai.conversation_state['generated_translation'] = translation
        session['generated_translation'] = translation
        
        logger.info(f"✅ Translation completed successfully ({len(translation)} chars)")
        
        return jsonify({
            'success': True,
            'translation': translation,
            'message': 'Translation completed successfully'
        })
    
    except Exception as e:
        logger.error(f"Error in translation: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/download_translation_txt', methods=['POST'])
def download_translation_txt():
    """Download Marathi translation as TXT"""
    try:
        data = request.json
        translation = data.get('translation', '')
        
        if not translation:
            return jsonify({'error': 'No translation available'}), 400
        
        # Create filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'marathi_translation_{timestamp}.txt'
        filepath = os.path.join('downloads', filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(translation)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain; charset=utf-8'
        )
    
    except Exception as e:
        logger.error(f"Error downloading translation TXT: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/download_translation_pdf', methods=['POST'])
def download_translation_pdf():
    """Download Marathi translation as PDF"""
    try:
        data = request.json
        translation = data.get('translation', '')
        
        if not translation:
            return jsonify({'error': 'No translation available'}), 400
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
        
        # Create styles
        styles = getSampleStyleSheet()
        
        # Setup Devanagari font support
        try:
            # FIRST: Try bundled font in project fonts directory
            # Then: Try system fonts
            font_paths = [
                os.path.join(os.path.dirname(__file__), 'fonts', 'NotoSansDevanagari-Regular.ttf'),  # Bundled font
                'C:/Windows/Fonts/NotoSansDevanagari-Regular.ttf',
                'C:/Windows/Fonts/Mangal.ttf',
                '/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf',  # Linux
                '/System/Library/Fonts/Supplemental/NotoSansDevanagari-Regular.ttf',  # macOS
            ]
            
            font_registered = False
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('Devanagari', font_path))
                        font_registered = True
                        logger.info(f"✅ Registered Devanagari font: {font_path}")
                        break
                    except Exception as e:
                        logger.warning(f"⚠️ Could not register font {font_path}: {e}")
                        continue
            
            if not font_registered:
                # Fallback: Use built-in font with Unicode support
                logger.warning("⚠️ No Devanagari font found, using default (may show boxes)")
        except Exception as e:
            logger.warning(f"⚠️ Font setup error: {e}, using default")
        
        # Create custom style with Devanagari font if available
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        if font_registered and 'Devanagari' in registered_fonts:
            normal_style = ParagraphStyle(
                'DevanagariNormal',
                parent=styles['Normal'],
                fontName='Devanagari',
                fontSize=11,
                leading=14,
                encoding='utf-8'
            )
            logger.info("✅ Using Devanagari font for PDF generation")
        else:
            # Fallback style - try to use a Unicode-capable font
            # ReportLab's default fonts don't support Devanagari well
            normal_style = ParagraphStyle(
                'UnicodeNormal',
                parent=styles['Normal'],
                fontSize=11,
                leading=14,
                encoding='utf-8'
            )
            logger.warning("⚠️ Using fallback font - Devanagari characters may not render correctly")
        
        story = []
        
        # Split translation into paragraphs
        paragraphs = translation.split('\n\n')
        
        for para in paragraphs:
            if para.strip():
                # All paragraphs are left-aligned (signature is now left-aligned too)
                para_text = para.strip()
                # Escape HTML special characters for ReportLab
                para_text = para_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                p = Paragraph(para_text, normal_style)
                story.append(p)
                story.append(Spacer(1, 12))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        # Create filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'marathi_translation_{timestamp}.pdf'
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    
    except Exception as e:
        logger.error(f"Error generating PDF: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/download_translation_txt_chat', methods=['POST'])
def download_translation_txt_chat():
    """Download Marathi translation as TXT (from chat)"""
    try:
        ai = get_constable_ai()
        translation = ai.conversation_state.get('generated_translation') or session.get('generated_translation')
        
        if not translation:
            return jsonify({'error': 'No translation available'}), 404
        
        # Get complainant name for filename
        collected_data = ai.conversation_state.get('collected_data', {})
        first_name = collected_data.get('first_name', 'marathi')
        surname = collected_data.get('surname', '')
        
        # Create filename based on complainant name
        if surname:
            complainant_name = f"{first_name}_{surname}".replace(' ', '_')
        else:
            complainant_name = first_name.replace(' ', '_')
        
        # Clean filename (remove special characters)
        complainant_name = re.sub(r'[^\w\-_]', '', complainant_name)
        
        filename = f'{complainant_name}_marathi_translation.txt'
        
        # Save to downloads folder
        filepath = os.path.join('downloads', filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(translation)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain; charset=utf-8'
        )
    
    except Exception as e:
        logger.error(f"Error downloading translation TXT: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/download_translation_pdf_chat', methods=['POST'])
def download_translation_pdf_chat():
    """Download Marathi translation as PDF (from chat)"""
    try:
        ai = get_constable_ai()
        translation = ai.conversation_state.get('generated_translation') or session.get('generated_translation')
        
        if not translation:
            return jsonify({'error': 'No translation available'}), 404
        
        # Get complainant name for filename
        collected_data = ai.conversation_state.get('collected_data', {})
        first_name = collected_data.get('first_name', 'marathi')
        surname = collected_data.get('surname', '')
        
        # Create filename based on complainant name
        if surname:
            complainant_name = f"{first_name}_{surname}".replace(' ', '_')
        else:
            complainant_name = first_name.replace(' ', '_')
        
        # Clean filename (remove special characters)
        complainant_name = re.sub(r'[^\w\-_]', '', complainant_name)
        
        filename = f'{complainant_name}_marathi_translation.pdf'
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
        
        # Create styles
        styles = getSampleStyleSheet()
        
        # Setup Devanagari font support (SAME AS UPLOAD PDF)
        try:
            # FIRST: Try bundled font in project fonts directory
            # Then: Try system fonts
            font_paths = [
                os.path.join(os.path.dirname(__file__), 'fonts', 'NotoSansDevanagari-Regular.ttf'),  # Bundled font
                'C:/Windows/Fonts/NotoSansDevanagari-Regular.ttf',
                'C:/Windows/Fonts/Mangal.ttf',
                '/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf',  # Linux
                '/System/Library/Fonts/Supplemental/NotoSansDevanagari-Regular.ttf',  # macOS
            ]
            
            font_registered = False
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('Devanagari', font_path))
                        font_registered = True
                        logger.info(f"✅ Registered Devanagari font: {font_path}")
                        break
                    except Exception as e:
                        logger.warning(f"⚠️ Could not register font {font_path}: {e}")
                        continue
            
            if not font_registered:
                # Fallback: Use built-in font with Unicode support
                logger.warning("⚠️ No Devanagari font found, using default (may show boxes)")
        except Exception as e:
            logger.warning(f"⚠️ Font setup error: {e}, using default")
        
        # Create custom style with Devanagari font if available
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        if font_registered and 'Devanagari' in registered_fonts:
            normal_style = ParagraphStyle(
                'DevanagariNormal',
                parent=styles['Normal'],
                fontName='Devanagari',
                fontSize=11,
                leading=14,
                encoding='utf-8'
            )
            logger.info("✅ Using Devanagari font for PDF generation")
        else:
            # Fallback style - try to use a Unicode-capable font
            # ReportLab's default fonts don't support Devanagari well
            normal_style = ParagraphStyle(
                'UnicodeNormal',
                parent=styles['Normal'],
                fontSize=11,
                leading=14,
                encoding='utf-8'
            )
            logger.warning("⚠️ Using fallback font - Devanagari characters may not render correctly")
        
        story = []
        
        # Split translation into paragraphs
        paragraphs = translation.split('\n\n')
        
        for para in paragraphs:
            if para.strip():
                # All paragraphs are left-aligned (signature is now left-aligned too)
                para_text = para.strip()
                # Escape HTML special characters for ReportLab
                para_text = para_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                p = Paragraph(para_text, normal_style)
                story.append(p)
                story.append(Spacer(1, 12))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    
    except Exception as e:
        logger.error(f"Error downloading translation PDF: {str(e)}", exc_info=True)
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/get_complaint_format', methods=['GET'])
def get_complaint_format():
    """Get complaint format details phase-wise"""
    format_data = {
        'phases': [
            {
                'phase': 1,
                'title': 'व्यक्तिगत जानकारी',
                'fields': [
                    'नाम', 'उपनाम', 'आयु', 'लिंग', 'राष्ट्रीयता', 
                    'शिक्षा', 'नौकरी', 'आधार नंबर', 'मोबाइल नंबर', 
                    'वर्तमान पते पर वर्ष', 'IMEI नंबर'
                ]
            },
            {
                'phase': 2,
                'title': 'पता विवरण',
                'fields': [
                    'वर्तमान पता', 'स्थायी पता'
                ]
            },
            {
                'phase': 3,
                'title': 'परिवार विवरण',
                'fields': [
                    'पिता का नाम', 'पिता की उम्र', 'माता का नाम', 'माता की उम्र',
                    'भाई/बहन नाम', 'भाई/बहन उम्र', 'पति/पत्नी नाम', 'पति/पत्नी उम्र',
                    'बच्चे का नाम', 'बच्चे की उम्र', 'आय का स्रोत', 'पारिवारिक आय'
                ]
            },
            {
                'phase': 4,
                'title': 'घटना विवरण',
                'fields': [
                    'घटना की तारीख', 'घटना का प्रकार', 'घटना का स्थान',
                    'घटना का विवरण', 'चोरी की राशि', 'वस्तु की कीमत'
                ]
            },
            {
                'phase': 5,
                'title': 'अपराधी विवरण',
                'fields': [
                    'अपराधी का विवरण', 'अपराधियों की संख्या', 'संबंधित धाराएं'
                ]
            },
            {
                'phase': 6,
                'title': 'अतिरिक्त जानकारी',
                'fields': [
                    'चोरी की वस्तुएं', 'अतिरिक्त जानकारी'
                ]
            }
        ]
    }
    return jsonify(format_data)

if __name__ == '__main__':
    logger.info("=" * 80)
    logger.info("🚀 Starting VikalpSahay - Conversational AI for Legal Complaint Report Drafting")
    logger.info("=" * 80)
    logger.info("📡 Backend will be initialized on first request")
    logger.info("🌐 Frontend available at: http://localhost:5000")
    logger.info("=" * 80)
    
    # Pre-initialize backend to ensure it's ready
    try:
        get_constable_ai()
        logger.info("✅ Backend pre-initialized successfully")
    except Exception as e:
        logger.warning(f"⚠️ Backend initialization deferred: {str(e)}")
        logger.info("   (Will initialize on first request)")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

