// Vue.js app for chat interface
const app = new Vue({
    el: '.container',
    data: {
        phases: [],
        expandedPhases: []
    },
    mounted() {
        this.loadComplaintFormat();
    },
    methods: {
        loadComplaintFormat() {
            fetch('/api/get_complaint_format')
                .then(response => response.json())
                .then(data => {
                    this.phases = data.phases;
                    // Expand first phase by default
                    if (this.phases.length > 0) {
                        this.expandedPhases = [1];
                    }
                })
                .catch(error => {
                    console.error('Error loading complaint format:', error);
                });
        },
        togglePhase(phaseNumber) {
            const index = this.expandedPhases.indexOf(phaseNumber);
            if (index > -1) {
                this.expandedPhases.splice(index, 1);
            } else {
                this.expandedPhases.push(phaseNumber);
            }
        }
    }
});

// Chat functionality
let currentTranslation = null;
let isProcessing = false;
let messageQueue = [];

// Ensure messages are processed sequentially
document.addEventListener('DOMContentLoaded', function() {
    const input = document.getElementById('userInput');
    if (input) {
        input.addEventListener('keydown', handleKeyDown);
    }
});

function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        if (!isProcessing) {
            sendMessage();
        }
    }
}

function setProcessingState(processing) {
    isProcessing = processing;
    const input = document.getElementById('userInput');
    const sendButton = document.getElementById('sendButton');
    const translationLink = document.querySelector('.translation-link');
    
    if (processing) {
        input.disabled = true;
        input.placeholder = 'प्रसंस्करण हो रहा है... कृपया प्रतीक्षा करें';
        sendButton.disabled = true;
        sendButton.style.opacity = '0.5';
        sendButton.style.cursor = 'not-allowed';
        
        // Disable translation engine button
        if (translationLink) {
            translationLink.style.pointerEvents = 'none';
            translationLink.style.opacity = '0.5';
            translationLink.style.cursor = 'not-allowed';
        }
    } else {
        input.disabled = false;
        input.placeholder = 'अपना संदेश यहाँ टाइप करें...';
        sendButton.disabled = false;
        sendButton.style.opacity = '1';
        sendButton.style.cursor = 'pointer';
        
        // Re-enable translation engine button
        if (translationLink) {
            translationLink.style.pointerEvents = 'auto';
            translationLink.style.opacity = '1';
            translationLink.style.cursor = 'pointer';
        }
        
        input.focus();
    }
}

function sendMessage() {
    const input = document.getElementById('userInput');
    const message = input.value.trim();
    
    if (!message || isProcessing) return;
    
    // Add user message to chat
    addMessageToChat(message, 'user');
    
    // Clear input
    input.value = '';
    
    // Set processing state - BLOCK INPUT
    setProcessingState(true);
    
    // Show loading indicator
    const loadingId = addMessageToChat('⏳ प्रसंस्करण हो रहा है... कृपया प्रतीक्षा करें', 'bot');
    
    // Send to backend
    fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: message })
    })
    .then(response => response.json())
    .then(data => {
        // Remove loading message
        removeMessage(loadingId);
        
        if (data.error) {
            addMessageToChat('❌ त्रुटि: ' + data.error, 'bot');
            setProcessingState(false);
            return;
        }
        
        // Update progress
        updateProgress(data.completion_percentage, data.missing_fields);
        
        // Check if translation is ready - show translation in chat
        if (data.generated_translation) {
            // Show translation with download buttons in chat
            showTranslationInChat(data.generated_translation, data.collected_data);
        }
        // Check if essay is ready - combine essay and response into ONE message
        else if (data.ready_for_essay && data.generated_essay) {
            // Show essay with translation prompt in ONE message
            showEssayInChat(data.generated_essay, data.collected_data, data.response);
        } else {
            // Regular bot response (no essay) - just show the response
            // The response will ask if user wants to generate essay
            addMessageToChat(data.response, 'bot');
        }
        
        // Re-enable input after processing
        setProcessingState(false);
    })
    .catch(error => {
        removeMessage(loadingId);
        console.error('Error:', error);
        addMessageToChat('❌ त्रुटि: सर्वर से कनेक्ट नहीं हो सका', 'bot');
        setProcessingState(false);
    });
}

function addMessageToChat(message, type, isHTML = false) {
    const chatContainer = document.getElementById('chatContainer');
    const messageDiv = document.createElement('div');
    const messageId = 'msg-' + Date.now();
    messageDiv.id = messageId;
    messageDiv.className = type + '-message';
    
    const time = new Date().toLocaleTimeString('hi-IN', { hour: '2-digit', minute: '2-digit' });
    
    if (isHTML) {
        messageDiv.innerHTML = `
            <div class="message-content">
                ${message}
            </div>
            <div class="message-time">${time}</div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="message-content">
                ${message.replace(/\n/g, '<br>')}
            </div>
            <div class="message-time">${time}</div>
        `;
    }
    
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
    
    return messageId;
}

function removeMessage(messageId) {
    const message = document.getElementById(messageId);
    if (message) {
        message.remove();
    }
}

function updateProgress(percentage, missingFields) {
    const progressSection = document.getElementById('progressSection');
    const completionPercentage = document.getElementById('completionPercentage');
    const progressFill = document.getElementById('progressFill');
    
    if (percentage > 0) {
        progressSection.style.display = 'block';
        completionPercentage.textContent = percentage.toFixed(0) + '%';
        progressFill.style.width = percentage + '%';
    } else {
        progressSection.style.display = 'none';
    }
}

function generateEssay() {
    fetch('/api/generate_essay', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            addMessageToChat('त्रुटि: ' + data.error, 'bot');
            return;
        }
        
        if (data.success && data.essay) {
            // Use collected_data from response, or fallback to empty object
            // Include translation prompt if available
            const translationPrompt = "✅ औपचारिक शिकायत रिपोर्ट तैयार हो गई है। यदि आप मराठी अनुवाद चाहते हैं, तो 'अनुवाद', 'मराठी', या 'translation' टाइप करें।";
            showEssayInChat(data.essay, data.collected_data || {}, translationPrompt);
        }
    })
    .catch(error => {
        console.error('Error generating essay:', error);
        addMessageToChat('त्रुटि: रिपोर्ट तैयार करने में समस्या', 'bot');
    });
}

function showEssayInChat(essay, collectedData, translationPrompt = '') {
    // Format essay with proper spacing
    const formattedEssay = formatEssay(essay);
    
    // Get complainant name for filename
    const firstName = collectedData?.first_name || 'complaint';
    const surname = collectedData?.surname || '';
    const complainantName = (firstName + (surname ? ' ' + surname : '')).trim().replace(/\s+/g, '_').replace(/[^\w\-_]/g, '');
    
    // Escape HTML in essay text
    const escapeHtml = (text) => {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    };
    
    const escapedEssay = escapeHtml(formattedEssay).replace(/\n/g, '<br>');
    
    // Escape translation prompt if provided
    const escapedPrompt = translationPrompt ? escapeHtml(translationPrompt) : '';
    
    // Create essay message with inline download button and translation prompt
    const essayMessage = `
        <div class="essay-content">
            <div class="essay-text">${escapedEssay}</div>
            <div class="essay-download">
                <button class="inline-download-btn" onclick="downloadEssay('${complainantName}')">
                    <span>📥</span> डाउनलोड
                </button>
            </div>
            ${escapedPrompt ? `<div class="translation-prompt">${escapedPrompt}</div>` : ''}
        </div>
    `;
    
    // Add as bot message in chat (ONE message with essay + download + prompt)
    addMessageToChat(essayMessage, 'bot', true);
}

function formatEssay(essay) {
    // Ensure proper paragraph separation and signature formatting
    let formatted = essay;
    
    // Ensure double newlines between paragraphs
    formatted = formatted.replace(/\n{3,}/g, '\n\n');
    
    // Ensure signature is left-aligned (no extra spaces)
    formatted = formatted.replace(/(हस्ताक्षर:|स्वाक्षरी:)/g, '\n\n\n\n$1');
    
    return formatted;
}

function downloadEssay(complainantName = 'complaint_report') {
    fetch('/api/download_essay')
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
            // Use complainant name for filename
            a.download = `${complainantName}_complaint_report.txt`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        })
        .catch(error => {
            console.error('Error downloading essay:', error);
            alert('डाउनलोड में त्रुटि हुई');
        });
}

function showTranslationInChat(translation, collectedData) {
    // Remove "मराठी अनुवाद:\n\n" prefix if present
    let cleanTranslation = translation;
    if (translation.startsWith("मराठी अनुवाद:\n\n")) {
        cleanTranslation = translation.replace("मराठी अनुवाद:\n\n", "");
    }
    
    // Format translation with proper spacing
    const formattedTranslation = formatEssay(cleanTranslation);
    
    // Get complainant name for filename
    const firstName = collectedData?.first_name || 'complaint';
    const surname = collectedData?.surname || '';
    const complainantName = (firstName + (surname ? ' ' + surname : '')).trim().replace(/\s+/g, '_').replace(/[^\w\-_]/g, '');
    
    // Escape HTML in translation text
    const escapeHtml = (text) => {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    };
    
    const escapedTranslation = escapeHtml(formattedTranslation).replace(/\n/g, '<br>');
    
    // Create translation message with inline download buttons (TXT and PDF)
    const translationMessage = `
        <div class="essay-content">
            <div class="essay-text">${escapedTranslation}</div>
            <div class="essay-download">
                <button class="inline-download-btn" onclick="downloadTranslationTxt('${complainantName}')" style="margin-right: 0.5rem;">
                    <span>📥</span> TXT डाउनलोड
                </button>
                <button class="inline-download-btn" onclick="downloadTranslationPdf('${complainantName}')">
                    <span>📄</span> PDF डाउनलोड
                </button>
            </div>
        </div>
    `;
    
    // Add as bot message in chat (ONE message with translation + download buttons)
    addMessageToChat(translationMessage, 'bot', true);
}

function downloadTranslationTxt(complainantName = 'marathi_translation') {
    fetch('/api/download_translation_txt_chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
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
        a.download = `${complainantName}_marathi_translation.txt`;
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

function downloadTranslationPdf(complainantName = 'marathi_translation') {
    fetch('/api/download_translation_pdf_chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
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
        a.download = `${complainantName}_marathi_translation.pdf`;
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

