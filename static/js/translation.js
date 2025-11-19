let selectedFile = null;
let currentTranslation = null;

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        if (file.type !== 'text/plain' && !file.name.endsWith('.txt')) {
            alert('कृपया केवल .txt फ़ाइल अपलोड करें');
            return;
        }
        
        selectedFile = file;
        showFileSelected(file.name);
        document.getElementById('translateBtn').disabled = false;
    }
}

function showFileSelected(fileName) {
    document.getElementById('fileSelected').style.display = 'flex';
    document.getElementById('fileName').textContent = fileName;
    document.querySelector('.upload-placeholder').style.display = 'none';
}

function clearFile() {
    selectedFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('fileSelected').style.display = 'none';
    document.querySelector('.upload-placeholder').style.display = 'block';
    document.getElementById('translateBtn').disabled = true;
    document.getElementById('translationResult').style.display = 'none';
}

function translateFile() {
    if (!selectedFile) {
        alert('कृपया पहले एक फ़ाइल चुनें');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    // Show loading
    const translateBtn = document.getElementById('translateBtn');
    const originalText = translateBtn.innerHTML;
    translateBtn.disabled = true;
    translateBtn.innerHTML = '<span>⏳</span> अनुवाद हो रहा है...';
    
    fetch('/api/translate', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        translateBtn.disabled = false;
        translateBtn.innerHTML = originalText;
        
        if (data.error) {
            alert('त्रुटि: ' + data.error);
            return;
        }
        
        if (data.success && data.translation) {
            currentTranslation = data.translation;
            showTranslation(data.translation);
        }
    })
    .catch(error => {
        translateBtn.disabled = false;
        translateBtn.innerHTML = originalText;
        console.error('Error:', error);
        alert('त्रुटि: अनुवाद में समस्या हुई');
    });
}

function showTranslation(translation) {
    const resultSection = document.getElementById('translationResult');
    const preview = document.getElementById('translationPreview');
    
    // Format translation with proper spacing
    const formattedTranslation = formatTranslation(translation);
    preview.textContent = formattedTranslation;
    
    resultSection.style.display = 'block';
    resultSection.scrollIntoView({ behavior: 'smooth' });
}

function formatTranslation(translation) {
    // Ensure proper paragraph separation and signature formatting
    let formatted = translation;
    
    // Ensure double newlines between paragraphs
    formatted = formatted.replace(/\n{3,}/g, '\n\n');
    
    // Ensure signature is left-aligned (no extra spaces)
    formatted = formatted.replace(/(स्वाक्षरी:)/g, '\n\n\n\n$1');
    
    return formatted;
}

function downloadTranslationTxt() {
    if (!currentTranslation) {
        alert('कोई अनुवाद उपलब्ध नहीं है');
        return;
    }
    
    // Get translation from server (for translation page)
    fetch('/api/download_translation_txt', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ translation: currentTranslation })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Download failed');
        }
        return response.blob();
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        // Use timestamp for filename
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
        a.download = `marathi_translation_${timestamp}.txt`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    })
    .catch(error => {
        console.error('Error downloading translation:', error);
        alert('डाउनलोड में त्रुटि हुई');
    });
}

function downloadTranslationPdf() {
    if (!currentTranslation) {
        alert('कोई अनुवाद उपलब्ध नहीं है');
        return;
    }
    
    // Get translation from server (for translation page)
    fetch('/api/download_translation_pdf', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ translation: currentTranslation })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('PDF generation failed');
        }
        return response.blob();
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        // Use timestamp for filename
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
        a.download = `marathi_translation_${timestamp}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    })
    .catch(error => {
        console.error('Error generating PDF:', error);
        alert('PDF बनाने में त्रुटि हुई');
    });
}

// Drag and drop functionality
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        fileInput.files = files;
        handleFileSelect({ target: fileInput });
    }
});

