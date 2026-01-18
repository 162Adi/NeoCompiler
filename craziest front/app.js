// Monaco Editor setup and API integration

let editor = null;
const API_URL = 'http://localhost:5000/compile';

// Example programs
const examples = {
    'for-loop': `int main() {
    for(int i = 0; i < 5; i++) {
        cout << i;
    }
}`,
    'while-loop': `int main() {
    int i = 0;
    while(i < 5) {
        cout << i;
        i++;
    }
}`,
    'nested-loops': `int main() {
    for(int i = 0; i < 3; i++) {
        for(int j = 0; j < 3; j++) {
            cout << i;
        }
    }
}`,
    'arrays': `int main() {
    int arr[5];
    for(int i = 0; i < 5; i++) {
        arr[i] = i * 2;
        cout << arr[i];
    }
}`
};

// Initialize Monaco Editor
require.config({ paths: { vs: 'https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs' } });

require(['vs/editor/editor.main'], function () {
    editor = monaco.editor.create(document.getElementById('editor'), {
        value: examples['for-loop'],
        language: 'cpp',
        theme: 'vs-dark',
        fontSize: 14,
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        automaticLayout: true,
        wordWrap: 'on'
    });

    // Initialize bot after editor is created
    setTimeout(initBot, 500);

    // Detect typing in editor
    editor.onDidChangeModelContent(() => {
        const bot = document.getElementById('code-bot');
        if (!bot) return;

        // Bot watches code being typed
        bot.classList.remove('error');
        bot.classList.add('typing');
        bot.classList.add('watching');

        // Clear previous timeout
        if (typingTimeout) {
            clearTimeout(typingTimeout);
        }

        // Remove typing class after a delay
        typingTimeout = setTimeout(() => {
            bot.classList.remove('typing');
        }, 1000);
    });
});

// Run button handler
document.getElementById('run-btn').addEventListener('click', async function () {
    const code = editor.getValue();
    const outputDiv = document.getElementById('output');
    const runBtn = document.getElementById('run-btn');
    const bot = document.getElementById('code-bot');

    // Bot celebrates when run is clicked
    if (bot) {
        bot.classList.remove('error');
        bot.classList.add('celebrating');
        setTimeout(() => {
            bot.classList.remove('celebrating');
        }, 2000);
    }

    // Show loading state
    runBtn.disabled = true;
    runBtn.innerHTML = '<span class="loading"></span> Running...';
    outputDiv.innerHTML = '<div class="output-line">⏳ Compiling and running your code...</div>';

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code: code })
        });

        const data = await response.json();

        // Reset button
        runBtn.disabled = false;
        runBtn.innerHTML = '<span class="btn-icon">▶</span> Run';

        // Display result
        if (data.status === 'success') {
            // Bot celebrates success
            if (bot) {
                bot.classList.remove('error');
                bot.classList.add('celebrating');
                setTimeout(() => {
                    bot.classList.remove('celebrating');
                }, 2000);
            }

            outputDiv.innerHTML = `
                <div class="output-line success">✅ Compilation Successful</div>
                <div class="output-line success">✅ Program Output:</div>
                <div class="output-line">${data.output || '(no output)'}</div>
            `;
        } else {
            // Bot gets sad on error
            if (bot) {
                bot.classList.remove('celebrating');
                bot.classList.add('error');
            }

            outputDiv.innerHTML = `
                <div class="output-line error">❌ Compilation Error</div>
                <div class="error-line">
                    <div><strong>Line ${data.line}:</strong> ${data.message}</div>
                    <div class="error-fix">👉 Fix: ${data.fix}</div>
                </div>
            `;
        }
    } catch (error) {
        // Reset button
        runBtn.disabled = false;
        runBtn.innerHTML = '<span class="btn-icon">▶</span> Run';

        // Bot gets sad on connection error too
        if (bot) {
            bot.classList.remove('celebrating');
            bot.classList.add('error');
        }

        // Show error
        outputDiv.innerHTML = `
            <div class="output-line error">❌ Connection Error</div>
            <div class="error-line">
                Could not connect to the compiler server.
                <div class="error-fix">Make sure the backend server is running on http://localhost:5000</div>
            </div>
        `;
        console.error('Error:', error);
    }
});

// Clear button handler
document.getElementById('clear-btn').addEventListener('click', function () {
    editor.setValue('');
    const bot = document.getElementById('code-bot');
    if (bot) {
        bot.classList.remove('error');
        bot.classList.remove('celebrating');
    }
    document.getElementById('output').innerHTML = `
        <div class="welcome-message">
            <p>✨ Write your C++ code and click <strong>Run</strong> to compile and execute.</p>
            <div class="features-list">
                <span class="feature-tag">int, float, char, bool</span>
                <span class="feature-tag">arrays []</span>
                <span class="feature-tag">for & while loops</span>
                <span class="feature-tag">if statements</span>
                <span class="feature-tag">AI error explanations</span>
            </div>
        </div>
    `;
});

// Example button handler
document.getElementById('example-btn').addEventListener('click', function () {
    const exampleKeys = Object.keys(examples);
    const randomExample = exampleKeys[Math.floor(Math.random() * exampleKeys.length)];
    editor.setValue(examples[randomExample]);
});

// Example program buttons
document.querySelectorAll('.example-btn').forEach(btn => {
    btn.addEventListener('click', function () {
        const exampleName = this.getAttribute('data-example');
        if (examples[exampleName]) {
            editor.setValue(examples[exampleName]);
        }
    });
});

// Keyboard shortcut: Ctrl+Enter to run
document.addEventListener('keydown', function (e) {
    if (e.ctrlKey && e.key === 'Enter') {
        document.getElementById('run-btn').click();
    }
});

// 3D Bot Interactions
let bot = null;
let botHead = null;
let leftEye = null;
let rightEye = null;
let editorSection = null;
let typingTimeout = null;

// Initialize bot after DOM loads
function initBot() {
    bot = document.getElementById('code-bot');
    if (!bot) return;

    botHead = bot.querySelector('.bot-head');
    leftEye = bot.querySelector('.left-eye');
    rightEye = bot.querySelector('.right-eye');
    editorSection = document.querySelector('.editor-section');

    if (!botHead || !leftEye || !rightEye || !editorSection) return;

    setupBotInteractions();
}

function setupBotInteractions() {

    // Make bot follow cursor
    document.addEventListener('mousemove', function (e) {
        if (!bot) return;

        const editorRect = editorSection.getBoundingClientRect();
        const botRect = bot.getBoundingClientRect();

        // Check if cursor is in editor area
        if (e.clientX >= editorRect.left && e.clientX <= editorRect.right &&
            e.clientY >= editorRect.top && e.clientY <= editorRect.bottom) {

            // Calculate relative position
            const relativeX = e.clientX - editorRect.left;
            const relativeY = e.clientY - editorRect.top;

            // Bot position in editor
            const botX = botRect.left - editorRect.left + botRect.width / 2;
            const botY = botRect.top - editorRect.top + botRect.height / 2;

            // Calculate angle to cursor
            const deltaX = relativeX - botX;
            const deltaY = relativeY - botY;
            const angle = Math.atan2(deltaY, deltaX) * (180 / Math.PI);

            // Rotate bot head to look at cursor
            botHead.style.transform = `rotateZ(${angle}deg)`;

            // Move eyes to follow cursor
            const eyeOffsetX = Math.min(Math.max(deltaX / 30, -3), 3);
            const eyeOffsetY = Math.min(Math.max(deltaY / 30, -2), 2);

            leftEye.style.transform = `translate(${eyeOffsetX}px, ${eyeOffsetY}px)`;
            rightEye.style.transform = `translate(${eyeOffsetX}px, ${eyeOffsetY}px)`;

            // Update eye pupils
            const leftPupil = leftEye.querySelector('.pupil');
            const rightPupil = rightEye.querySelector('.pupil');

            if (leftPupil && rightPupil) {
                const pupilOffsetX = Math.min(Math.max(deltaX / 20, -2), 2);
                const pupilOffsetY = Math.min(Math.max(deltaY / 20, -1.5), 1.5);
                leftPupil.style.transform = `translate(calc(-50% + ${pupilOffsetX}px), calc(-50% + ${pupilOffsetY}px))`;
                rightPupil.style.transform = `translate(calc(-50% + ${pupilOffsetX}px), calc(-50% + ${pupilOffsetY}px))`;
            }

            // Add watching class
            bot.classList.add('cursor-follow');
        } else {
            // Reset when cursor leaves editor
            botHead.style.transform = 'rotateZ(0deg)';
            leftEye.style.transform = 'translate(0, 0)';
            rightEye.style.transform = 'translate(0, 0)';

            // Reset pupils
            const leftPupil = leftEye.querySelector('.pupil');
            const rightPupil = rightEye.querySelector('.pupil');
            if (leftPupil && rightPupil) {
                leftPupil.style.transform = 'translate(-50%, -50%)';
                rightPupil.style.transform = 'translate(-50%, -50%)';
            }

            bot.classList.remove('cursor-follow');
        }
    });
}



