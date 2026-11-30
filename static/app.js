const messagesEl  = document.getElementById('messages');
const inputEl     = document.getElementById('input');
const sendBtn     = document.getElementById('send-btn');
const groupInput  = document.getElementById('group-input');
const groupStatus = document.getElementById('group-status');
let history = [];

function sendSchedule() {
    inputEl.value = 'Show my schedule for this week';
    send();
}

groupInput.addEventListener('input', () => {
    const val = groupInput.value.trim();
    groupStatus.textContent = val
        ? `Schedule queries will use group ${val.toUpperCase()}`
        : 'Enter your group to get live schedule data';
});

document.querySelectorAll('.chip').forEach(btn => {
    btn.addEventListener('click', () => {
        document.getElementById('chips')?.remove();
        inputEl.value = btn.textContent;
        send();
    });
});

inputEl.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
});
sendBtn.addEventListener('click', send);

function botAvatar() {
    return `<div class="w-8 h-8 bg-[#FF5000] rounded-full flex items-center justify-center flex-shrink-0 mt-0.5 shadow">
                <span class="text-white text-xs font-bold">M</span>
            </div>`;
}

function addMessage(role, html) {
    const isUser = role === 'user';
    const wrap = document.createElement('div');
    wrap.className = `msg-in flex gap-2 ${isUser ? 'flex-row-reverse' : ''}`;
    if (!isUser) wrap.innerHTML = botAvatar();

    const bubble = document.createElement('div');
    bubble.className = isUser
        ? 'bg-[#FF5000] text-white rounded-2xl rounded-tr-none px-4 py-3 shadow-sm max-w-md text-sm leading-relaxed ml-10'
        : 'bg-white text-gray-800 rounded-2xl rounded-tl-none px-4 py-3 shadow-sm max-w-md text-sm leading-relaxed';
    bubble.innerHTML = html;
    wrap.appendChild(bubble);
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
}

function showTyping() {
    const wrap = document.createElement('div');
    wrap.id = 'typing';
    wrap.className = 'msg-in flex gap-2';
    wrap.innerHTML = botAvatar() + `
        <div class="bg-white rounded-2xl rounded-tl-none px-4 py-3 shadow-sm flex items-center gap-1">
            <span class="dot w-2 h-2 bg-gray-400 rounded-full block"></span>
            <span class="dot w-2 h-2 bg-gray-400 rounded-full block"></span>
            <span class="dot w-2 h-2 bg-gray-400 rounded-full block"></span>
        </div>`;
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
}

function mdToHtml(text) {
    text = text
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');

    // Group consecutive "- " lines into a single <ul>
    text = text.replace(/(^- .+$(\n^- .+$)*)/gm, match => {
        const items = match.split('\n')
            .map(line => `<li class="ml-4 list-disc">${line.slice(2)}</li>`)
            .join('');
        return `<ul class="mt-1">${items}</ul>`;
    });

    return text
        .replace(/\n{2,}/g, '</p><p class="mt-2">')
        .replace(/\n/g, '<br>');
}

async function send() {
    const text = inputEl.value.trim();
    if (!text || sendBtn.disabled) return;

    document.getElementById('chips')?.remove();
    sendBtn.disabled = true;
    inputEl.value = '';

    addMessage('user', text.replace(/</g, '&lt;'));
    showTyping();

    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text, history, student_group: groupInput.value.trim() })
        });
        const data = await res.json();
        document.getElementById('typing')?.remove();

        const reply = data.reply || 'Sorry, something went wrong. Please try again.';
        addMessage('model', mdToHtml(reply));
        history.push({ role: 'user',  content: text  });
        history.push({ role: 'model', content: reply });
    } catch {
        document.getElementById('typing')?.remove();
        addMessage('model', 'Connection error. Make sure the Flask server is running.');
    }

    sendBtn.disabled = false;
    inputEl.focus();
}
