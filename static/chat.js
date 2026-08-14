// Target HTML Elements
const sendBtn = document.getElementById('send-btn');
const userInput = document.getElementById('message');
const chatWindow = document.getElementById('chat');

// Helper function to append messages with modern styling behavior
function appendMessage(text, sender) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', sender); 
    msgDiv.textContent = text;
    chatWindow.appendChild(msgDiv);
    
    // Smooth scroll down to view the newest message
    chatWindow.scrollTo({
        top: chatWindow.scrollHeight,
        behavior: 'smooth'
    });
}

// Controls the interactive loading state of the application interface
function toggleLoadingState(isLoading) {
    if (isLoading) {
        // Create and display a placeholder typing indicator
        const typingIndicator = document.createElement('div');
        typingIndicator.id = 'typing-indicator';
        typingIndicator.classList.add('message', 'bot');
        typingIndicator.textContent = 'Typing...';
        chatWindow.appendChild(typingIndicator);
        
        // Disable controls to prevent spamming messages
        sendBtn.disabled = true;
        userInput.disabled = true;
    } else {
        // Remove placeholder indicator once data settles
        const indicator = document.getElementById('typing-indicator');
        if (indicator) indicator.remove();
        
        // Reactivate controls for user input
        sendBtn.disabled = false;
        userInput.disabled = false;
        userInput.focus(); // Keep cursor inside the text box
    }
}

function sendMessage() {
    const messageText = userInput.value.trim();
    if (!messageText) return; 

    // 1. Render user message instantly
    appendMessage(messageText, 'user');
    userInput.value = ''; 

    // 2. Set UI loading environment status
    toggleLoadingState(true);

    // 3. Process backend connection
    fetch('/get_response', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: messageText }),
    })
    .then(response => {
        if (!response.ok) throw new Error('Server error');
        return response.json();
    })
    .then(data => {
        toggleLoadingState(false);
        // 4. Render the white text response bubble from bot
        appendMessage(data.response, 'bot');
    })
    .catch(error => {
        toggleLoadingState(false);
        console.error('Network Error:', error);
        appendMessage('Connection error. Is Python running?', 'bot');
    });
}

// User Action Event Bindings
sendBtn.addEventListener('click', sendMessage);

userInput.addEventListener('keypress', function(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
});
