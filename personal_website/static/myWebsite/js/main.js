const menuToggle = document.querySelector('.menu-toggle');
const navLinks = document.querySelector('.nav-links');

menuToggle?.addEventListener('click', () => {
    const isOpen = navLinks.classList.toggle('open');
    menuToggle.setAttribute('aria-expanded', String(isOpen));
});

document.querySelectorAll('.nav-links a').forEach((link) => {
    link.addEventListener('click', () => {
        navLinks.classList.remove('open');
        menuToggle?.setAttribute('aria-expanded', 'false');
    });
});

document.querySelectorAll('.faq-item button').forEach((button) => {
    button.addEventListener('click', () => {
        const item = button.closest('.faq-item');
        const isOpen = item.classList.toggle('open');
        button.setAttribute('aria-expanded', String(isOpen));
    });
});

const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
        }
    });
}, { threshold: 0.12 });

document.querySelectorAll('.reveal').forEach((element) => observer.observe(element));

const chatWidget = document.querySelector('.chat-widget');
const chatPanel = chatWidget?.querySelector('.chat-panel');
const chatLauncher = chatWidget?.querySelector('.chat-launcher');
const chatClose = chatWidget?.querySelector('.chat-close');
const chatForm = chatWidget?.querySelector('.chat-form');
const chatInput = chatWidget?.querySelector('#chat-input');
const chatMessages = chatWidget?.querySelector('.chat-messages');

const setChatOpen = (isOpen) => {
    if (!chatPanel || !chatLauncher) return;
    chatPanel.hidden = !isOpen;
    chatLauncher.setAttribute('aria-expanded', String(isOpen));
    chatLauncher.setAttribute('aria-label', isOpen ? 'Close chat' : 'Open chat');
    if (isOpen) chatInput?.focus();
};

chatLauncher?.addEventListener('click', () => {
    setChatOpen(chatPanel?.hidden ?? true);
});
chatClose?.addEventListener('click', () => setChatOpen(false));

document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && chatPanel && !chatPanel.hidden) {
        setChatOpen(false);
        chatLauncher?.focus();
    }
});

const addChatMessage = (text, sender, extraClass = '') => {
    if (!chatMessages) return null;
    const message = document.createElement('p');
    message.className = `chat-message ${sender}-message ${extraClass}`.trim();
    message.textContent = text;
    chatMessages.append(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return message;
};

chatWidget?.querySelectorAll('.chat-suggestions button').forEach((button) => {
    button.addEventListener('click', () => {
        if (!chatInput || !chatForm) return;
        chatInput.value = button.textContent.trim();
        chatForm.requestSubmit();
    });
});

chatForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!chatInput || !chatMessages || !chatWidget) return;

    const message = chatInput.value.trim();
    if (!message) return;

    addChatMessage(message, 'user');
    chatInput.value = '';
    const sendButton = chatForm.querySelector('button[type="submit"]');
    sendButton.disabled = true;
    const typingMessage = addChatMessage('Thinking...', 'assistant', 'chat-typing');

    try {
        const csrfToken = chatForm.querySelector('[name="csrfmiddlewaretoken"]')?.value;
        const response = await fetch(chatWidget.dataset.chatUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: new URLSearchParams({ message }),
        });
        const data = await response.json();
        typingMessage?.remove();
        if (!response.ok) throw new Error(data.error || 'Unable to send your message.');
        addChatMessage(data.reply, 'assistant');
    } catch (error) {
        typingMessage?.remove();
        addChatMessage(
            error instanceof Error ? error.message : 'Something went wrong. Please try again.',
            'assistant',
            'chat-error',
        );
    } finally {
        sendButton.disabled = false;
        chatInput.focus();
    }
});
