const chatContainer = document.getElementById('chatContainer');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');

function addMessage(text, isUser, extraInfo = null) {
    const welcomeMsg = document.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    if (isUser) {
        contentDiv.textContent = text;
    } else {
        const responseDiv = document.createElement('div');
        responseDiv.className = 'message-response';
        responseDiv.textContent = text;
        contentDiv.appendChild(responseDiv);
        
        if (extraInfo) {
            const infoDiv = document.createElement('div');
            infoDiv.className = 'message-info';
            infoDiv.textContent = `Intención: ${extraInfo.intencion} | Confianza: ${(extraInfo.confianza * 100).toFixed(1)}%`;
            contentDiv.appendChild(infoDiv);
        }
    }

    messageDiv.appendChild(contentDiv);
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function addLoadingMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';
    messageDiv.id = 'loadingMessage';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = '<span class="loading"></span> <span class="loading"></span> <span class="loading"></span>';

    messageDiv.appendChild(contentDiv);
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function removeLoadingMessage() {
    const loadingMsg = document.getElementById('loadingMessage');
    if (loadingMsg) {
        loadingMsg.remove();
    }
}

async function sendMessage() {
    const consulta = userInput.value.trim();
    
    if (!consulta) return;

    addMessage(consulta, true);
    userInput.value = '';
    sendBtn.disabled = true;
    addLoadingMessage();

    try {
        const response = await fetch('/consultar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ consulta: consulta })
        });

        const data = await response.json();
        removeLoadingMessage();

        if (response.ok) {
            addMessage(data.respuesta, false, {
                intencion: data.intencion,
                confianza: data.confianza
            });
        } else {
            addMessage(`Error: ${data.error}`, false);
        }
    } catch (error) {
        removeLoadingMessage();
        addMessage(`Error de conexión: ${error.message}`, false);
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
}

sendBtn.addEventListener('click', sendMessage);

userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

userInput.focus();