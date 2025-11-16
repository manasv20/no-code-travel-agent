const API_BASE_URL = window.location.origin;

let isLoading = false;
let progressInterval = null;

// Initialize - set default dates
document.addEventListener('DOMContentLoaded', () => {
    const today = new Date();
    const nextWeek = new Date(today);
    nextWeek.setDate(today.getDate() + 7);
    
    document.getElementById('startDate').value = today.toISOString().split('T')[0];
    document.getElementById('endDate').value = nextWeek.toISOString().split('T')[0];
    
    // Enter key to send message
    document.getElementById('message-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
});

function fillQuickInput(text) {
    document.getElementById('message-input').value = text;
    document.getElementById('message-input').focus();
}

function showForm() {
    document.getElementById('form-container').style.display = 'block';
    document.getElementById('form-container').scrollIntoView({ behavior: 'smooth' });
}

function hideForm() {
    document.getElementById('form-container').style.display = 'none';
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const message = input.value.trim();
    
    if (!message || isLoading) return;
    
    // Add user message to chat
    addMessage(message, 'user');
    input.value = '';
    
    // Show progress tracker
    const progressId = addProgressTracker();
    
    try {
        // Create AbortController for timeout
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 180000); // 3 minute timeout
        
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message }),
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        clearProgressTracker(progressId);
        
        if (!response.ok) {
            const error = await response.json();
            addMessage(`Error: ${error.message || 'Something went wrong'}`, 'bot', true);
            return;
        }
        
        const data = await response.json();
        
        // Add bot response
        addMessage(data.response || 'I\'ve generated your itinerary!', 'bot');
        
        // Show detailed results if available
        if (data.itinerary) {
            displayResults(data);
        }
        
    } catch (error) {
        clearProgressTracker(progressId);
        if (error.name === 'AbortError') {
            addMessage('⏱️ Request timed out. The itinerary generation is taking longer than expected. Please try again or use a simpler query.', 'bot', true);
        } else {
            addMessage(`Error: ${error.message || 'Something went wrong. Please try again.'}`, 'bot', true);
        }
    }
}

async function submitForm(event) {
    event.preventDefault();
    
    if (isLoading) return;
    
    const formData = new FormData(event.target);
    const data = {
        destination: formData.get('destination'),
        origin: formData.get('origin') || '',
        startDate: formData.get('startDate'),
        endDate: formData.get('endDate'),
        budget: parseInt(formData.get('budget')),
        travelers: parseInt(formData.get('travelers')),
        ageGroup: formData.get('ageGroup'),
        preferences: formData.get('preferences') || '',
        specialOccasions: formData.get('specialOccasions') || ''
    };
    
    // Add user message to chat
    addMessage(`Planning trip to ${data.destination} from ${data.startDate} to ${data.endDate} with $${data.budget} budget`, 'user');
    
    // Show progress tracker
    const progressId = addProgressTracker();
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/plan`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        clearProgressTracker(progressId);
        
        if (!response.ok) {
            const error = await response.json();
            addMessage(`Error: ${error.error || 'Something went wrong'}`, 'bot', true);
            return;
        }
        
        const result = await response.json();
        
        // Format response message
        const summary = result.itinerary?.summary || 'Your itinerary has been generated!';
        addMessage(summary, 'bot');
        
        // Show detailed results
        displayResults(result);
        
        // Hide form
        hideForm();
        
    } catch (error) {
        clearProgressTracker(progressId);
        addMessage(`Error: ${error.message}`, 'bot', true);
    }
}

function addMessage(text, type, isError = false) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    if (isError) {
        contentDiv.style.background = '#fee';
        contentDiv.style.color = '#c33';
    }
    
    // Format text with line breaks
    const formattedText = text.split('\n').map(line => {
        if (line.trim().startsWith('**') && line.trim().endsWith('**')) {
            return `<strong>${line.replace(/\*\*/g, '')}</strong>`;
        }
        return line;
    }).join('<br>');
    
    contentDiv.innerHTML = formattedText;
    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addProgressTracker() {
    const messagesContainer = document.getElementById('chat-messages');
    const progressDiv = document.createElement('div');
    progressDiv.className = 'message bot-message';
    progressDiv.id = 'progress-tracker';
    
    const steps = [
        { id: 'extract', icon: '🔍', label: 'Extracting travel details', status: 'pending' },
        { id: 'weather', icon: '🌤️', label: 'Getting weather forecast', status: 'pending' },
        { id: 'activities', icon: '🎯', label: 'Finding activities & restaurants', status: 'pending' },
        { id: 'hotels', icon: '🏨', label: 'Searching hotels', status: 'pending' },
        { id: 'flights', icon: '✈️', label: 'Finding flights', status: 'pending' },
        { id: 'transport', icon: '🚗', label: 'Checking transportation', status: 'pending' },
        { id: 'generate', icon: '🤖', label: 'Generating itinerary with AI', status: 'pending' }
    ];
    
    let html = '<div class="progress-container">';
    html += '<div class="progress-header">🚀 Planning your trip...</div>';
    html += '<div class="progress-steps">';
    
    steps.forEach((step, index) => {
        html += `
            <div class="progress-step" id="step-${step.id}">
                <div class="step-icon">${step.icon}</div>
                <div class="step-content">
                    <div class="step-label">${step.label}</div>
                    <div class="step-status" id="status-${step.id}">Waiting...</div>
                </div>
                <div class="step-indicator">
                    <div class="spinner" id="spinner-${step.id}"></div>
                </div>
            </div>
        `;
    });
    
    html += '</div></div>';
    
    progressDiv.innerHTML = html;
    messagesContainer.appendChild(progressDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    isLoading = true;
    
    // Simulate progress updates (since we can't stream yet)
    let currentStep = 0;
    progressInterval = setInterval(() => {
        if (currentStep < steps.length) {
            updateProgressStep(steps[currentStep].id, 'running');
            if (currentStep > 0) {
                updateProgressStep(steps[currentStep - 1].id, 'completed');
            }
            currentStep++;
        }
    }, 2000); // Update every 2 seconds
    
    return 'progress-tracker';
}

function updateProgressStep(stepId, status) {
    const stepEl = document.getElementById(`step-${stepId}`);
    const statusEl = document.getElementById(`status-${stepId}`);
    const spinnerEl = document.getElementById(`spinner-${stepId}`);
    
    if (!stepEl) return;
    
    stepEl.className = `progress-step ${status}`;
    
    if (status === 'running') {
        statusEl.textContent = 'In progress...';
        if (spinnerEl) spinnerEl.style.display = 'block';
    } else if (status === 'completed') {
        statusEl.textContent = 'Done!';
        if (spinnerEl) spinnerEl.style.display = 'none';
        stepEl.innerHTML = stepEl.innerHTML.replace(/<div class="spinner[^"]*"[^>]*><\/div>/, '✅');
    } else if (status === 'error') {
        statusEl.textContent = 'Error';
        if (spinnerEl) spinnerEl.style.display = 'none';
    }
}

function clearProgressTracker(id) {
    const progressMsg = document.getElementById(id);
    if (progressMsg) {
        if (progressInterval) {
            clearInterval(progressInterval);
            progressInterval = null;
        }
        // Mark all steps as completed
        const steps = progressMsg.querySelectorAll('.progress-step');
        steps.forEach(step => {
            step.className = 'progress-step completed';
            const stepId = step.id.replace('step-', '');
            const statusEl = document.getElementById(`status-${stepId}`);
            if (statusEl) statusEl.textContent = 'Done!';
        });
        // Remove after a delay to show completion
        setTimeout(() => {
            if (progressMsg.parentNode) {
                progressMsg.remove();
            }
        }, 2000);
    }
    isLoading = false;
}

function displayResults(data) {
    const resultsContainer = document.getElementById('results-container');
    const resultsContent = document.getElementById('results-content');
    
    if (!data.itinerary) return;
    
    let html = '';
    
    // Summary
    if (data.itinerary.summary) {
        html += `<div class="itinerary-day"><h3>📋 Trip Summary</h3><p>${data.itinerary.summary}</p></div>`;
    }
    
    // Day-by-day itinerary
    if (data.itinerary.itinerary && Array.isArray(data.itinerary.itinerary)) {
        data.itinerary.itinerary.forEach(day => {
            html += `
                <div class="itinerary-day">
                    <h3>Day ${day.day} - ${day.date || ''}</h3>
                    ${day.activities ? `<p><strong>Activities:</strong> ${Array.isArray(day.activities) ? day.activities.join(', ') : day.activities}</p>` : ''}
                    ${day.meals ? `<p><strong>Meals:</strong> ${Array.isArray(day.meals) ? day.meals.join(', ') : day.meals}</p>` : ''}
                    ${day.accommodation ? `<p><strong>Accommodation:</strong> ${day.accommodation}</p>` : ''}
                    ${day.transportation ? `<p><strong>Transportation:</strong> ${day.transportation}</p>` : ''}
                    ${day.estimated_cost ? `<p><strong>Estimated Cost:</strong> $${day.estimated_cost}</p>` : ''}
                </div>
            `;
        });
    }
    
    // Total cost
    if (data.itinerary.total_estimated_cost) {
        html += `<div class="itinerary-day"><h3>💰 Total Estimated Cost</h3><p>$${data.itinerary.total_estimated_cost}</p></div>`;
    }
    
    // Evaluation
    if (data.evaluation && data.evaluation.overall_score) {
        html += `
            <div class="itinerary-day">
                <h3>⭐ Quality Score: ${data.evaluation.overall_score}/100</h3>
                ${data.evaluation.strengths ? `<p><strong>Strengths:</strong> ${Array.isArray(data.evaluation.strengths) ? data.evaluation.strengths.join(', ') : data.evaluation.strengths}</p>` : ''}
            </div>
        `;
    }
    
    resultsContent.innerHTML = html;
    resultsContainer.style.display = 'block';
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
}
