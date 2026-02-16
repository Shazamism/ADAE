const { app, BrowserWindow, screen, ipcMain, Tray, Menu } = require('electron');
const path = require('path');
const { exec } = require('child_process');

let mainWindow;
let animationWindow = null;
let tray = null;

function createWindow() {
    const { width, height } = screen.getPrimaryDisplay().workAreaSize;

    mainWindow = new BrowserWindow({
        width: 120,
        height: 120,
        x: width - 150,
        y: height - 150,
        frame: false,
        transparent: true,
        alwaysOnTop: true,
        skipTaskbar: true,
        webPreferences: {
            nodeIntegration: true,
            contextIsolation: false
        }
    });

    mainWindow.loadFile('index.html');

    // Uncomment to debug
    // mainWindow.webContents.openDevTools({ mode: 'detach' });
}

function createTray() {
    // Ideally use a real icon path here, creating a dummy check for now or assuming icon.ico exists
    // tray = new Tray(path.join(__dirname, 'icon.ico'));
    // const contextMenu = Menu.buildFromTemplate([
    //    { label: 'Open Tutor', click: () => launchUnity() },
    //    { label: 'Quit', click: () => app.quit() }
    // ]);
    // tray.setToolTip('ADAE AI Assistant');
    // tray.setContextMenu(contextMenu);
}

function launchUnity() {
    // Placeholder command to launch the build
    // exec('path/to/ADAE.exe', (err) => {
    //  if (err) console.error(err);
    // });
    console.log("Launching Unity Environment...");
}

app.whenReady().then(() => {
    createWindow();
    createTray();

    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
});

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
});

ipcMain.on('widget-click', () => {
    // launchUnity(); // Old behavior
    // Restore/Focus if needed
    if (mainWindow) {
        mainWindow.restore();
        mainWindow.focus();
    }
});

ipcMain.on('resize-window', (event, { width, height }) => {
    if (mainWindow) {
        mainWindow.setSize(width, height);
    }
});

ipcMain.handle('get-window-position', () => {
    if (mainWindow) {
        return mainWindow.getPosition();
    }
    return [0, 0];
});

ipcMain.on('set-window-position', (event, x, y) => {
    if (mainWindow) {
        mainWindow.setPosition(x, y);
    }
});

ipcMain.on('show-animation', (event, animationData) => {
    createAnimationWindow(animationData);
});

ipcMain.on('close-animation', () => {
    if (animationWindow && !animationWindow.isDestroyed()) {
        animationWindow.close();
        animationWindow = null;
    }
});

function createAnimationWindow(animationData) {
    // Close existing animation window if any
    if (animationWindow && !animationWindow.isDestroyed()) {
        animationWindow.close();
    }

    const { width: screenWidth, height: screenHeight } = screen.getPrimaryDisplay().workAreaSize;

    animationWindow = new BrowserWindow({
        width: Math.min(1200, screenWidth - 100),
        height: Math.min(800, screenHeight - 100),
        x: Math.max(50, (screenWidth - 1200) / 2),
        y: Math.max(50, (screenHeight - 800) / 2),
        frame: true,
        transparent: false,
        alwaysOnTop: false,
        skipTaskbar: false,
        resizable: true,
        minimizable: true,
        maximizable: true,
        closable: true,
        webPreferences: {
            nodeIntegration: true,
            contextIsolation: false
        },
        title: 'ADAE Animation - ' + (animationData.concept || 'Interactive Animation'),
        icon: path.join(__dirname, 'icon.ico') // Add icon if available
    });

    // Create HTML content for animation window
    const animationHTML = `
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>ADAE Animation</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');

        body {
            margin: 0;
            padding: 30px;
            background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%);
            font-family: 'Inter', sans-serif;
            color: white;
            overflow: auto;
            min-height: 100vh;
        }

        .animation-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
        }

        .animation-title {
            font-size: 48px;
            font-weight: bold;
            color: #3b82f6;
            margin-bottom: 20px;
            text-align: center;
            text-shadow: 0 4px 8px rgba(0, 0, 0, 0.8);
        }

        .step-info {
            font-size: 18px;
            color: #e2e8f0;
            margin-bottom: 20px;
            text-align: center;
        }

        .animation-svg-container {
            width: 90%;
            height: 50vh;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            border: 2px solid rgba(59, 130, 246, 0.3);
            box-shadow: 0 16px 64px rgba(59, 130, 246, 0.3);
            margin: 20px 0;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
        }

        .step-content {
            font-size: 16px;
            color: #e2e8f0;
            margin: 20px 0;
            text-align: center;
            line-height: 1.6;
            max-width: 80%;
        }

        .navigation {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 20px;
            margin: 20px 0;
        }

        .nav-btn {
            background: rgba(59, 130, 246, 0.8);
            border: 1px solid rgba(59, 130, 246, 0.5);
            border-radius: 10px;
            color: white;
            font-size: 16px;
            padding: 10px 20px;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .nav-btn:hover:not(:disabled) {
            background: rgba(59, 130, 246, 1);
            transform: scale(1.05);
        }

        .nav-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .step-indicator {
            font-size: 14px;
            color: #a0aec0;
        }

        .close-btn {
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 50%;
            width: 50px;
            height: 50px;
            color: white;
            font-size: 24px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s;
        }

        .close-btn:hover {
            background: rgba(255, 255, 255, 0.2);
            transform: scale(1.1);
        }

        .progress-dots {
            display: flex;
            justify-content: center;
            gap: 8px;
            margin: 10px 0;
        }

        .dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.3);
            cursor: pointer;
            transition: all 0.2s;
        }

        .dot.active {
            background: #3b82f6;
            transform: scale(1.2);
        }
    </style>
</head>
<body>
    <button class="close-btn" onclick="closeWindow()">✕</button>

    <div class="animation-container">
        <div class="animation-title">${animationData.concept || 'Interactive Animation'}</div>
        <div class="step-info" id="step-info">Step 1 of ${animationData.total_steps || 1}</div>

        <div class="animation-svg-container" id="svg-container">
            ${animationData.animation_steps && animationData.animation_steps.length > 0
                ? animationData.animation_steps[0].svg_animation
                : (animationData.animation_svg || '<div style="color: #666;">No animation available</div>')}
        </div>

        <div class="step-content" id="step-content">
            ${animationData.animation_steps && animationData.animation_steps.length > 0
                ? animationData.animation_steps[0].explanation
                : (animationData.visual_metaphor || '')}
        </div>

        ${animationData.total_steps > 1 ? `
        <div class="progress-dots" id="progress-dots">
            ${Array.from({length: animationData.total_steps}, (_, i) =>
                `<div class="dot ${i === 0 ? 'active' : ''}" onclick="goToStep(${i + 1})"></div>`
            ).join('')}
        </div>

        <div class="navigation">
            <button class="nav-btn" id="prev-btn" onclick="previousStep()" disabled>
                <span>⬅️</span> Previous
            </button>
            <span class="step-indicator" id="step-indicator">Step 1 of ${animationData.total_steps}</span>
            <button class="nav-btn" id="next-btn" onclick="nextStep()">
                Next <span>➡️</span>
            </button>
        </div>
        ` : ''}
    </div>

    <script>
        const { ipcRenderer } = require('electron');

        let currentStep = 1;
        const totalSteps = ${animationData.total_steps || 1};
        const animationSteps = ${JSON.stringify(animationData.animation_steps || [])};

        function closeWindow() {
            ipcRenderer.send('close-animation');
        }

        function updateDisplay() {
            if (animationSteps.length === 0) return;

            const stepData = animationSteps[currentStep - 1];
            document.getElementById('step-info').textContent = \`Step \${currentStep} of \${totalSteps}: \${stepData.title}\`;
            document.getElementById('step-indicator').textContent = \`Step \${currentStep} of \${totalSteps}\`;
            document.getElementById('svg-container').innerHTML = stepData.svg_animation;
            document.getElementById('step-content').textContent = stepData.explanation;

            // Update progress dots
            const dots = document.querySelectorAll('.dot');
            dots.forEach((dot, index) => {
                dot.classList.toggle('active', index === currentStep - 1);
            });

            // Update navigation buttons
            document.getElementById('prev-btn').disabled = currentStep === 1;
            document.getElementById('next-btn').disabled = currentStep === totalSteps;
            document.getElementById('next-btn').innerHTML = currentStep === totalSteps
                ? 'Finish <span>✅</span>'
                : 'Next <span>➡️</span>';

            // Scale SVG to fit container
            setTimeout(() => {
                const svgElement = document.querySelector('#svg-container svg');
                if (svgElement) {
                    svgElement.style.width = '100%';
                    svgElement.style.height = '100%';
                    svgElement.style.maxWidth = '100%';
                    svgElement.style.maxHeight = '100%';
                    svgElement.setAttribute('preserveAspectRatio', 'xMidYMid meet');
                }
            }, 100);
        }

        function nextStep() {
            if (currentStep < totalSteps) {
                currentStep++;
                updateDisplay();
            } else {
                // Loop back to first step instead of closing
                currentStep = 1;
                updateDisplay();
            }
        }

        function previousStep() {
            if (currentStep > 1) {
                currentStep--;
                updateDisplay();
            }
        }

        function goToStep(step) {
            currentStep = step;
            updateDisplay();
        }

        // Keyboard navigation
        window.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                closeWindow();
            } else if (e.key === 'ArrowRight' || e.key === ' ') {
                e.preventDefault();
                nextStep();
            } else if (e.key === 'ArrowLeft') {
                e.preventDefault();
                previousStep();
            }
        });

        // Initialize display
        window.addEventListener('load', () => {
            updateDisplay();

            // Auto-advance animation every 3 seconds
            setInterval(() => {
                nextStep();
            }, 3000);
        });
    </script>
</body>
</html>`;

    // Load the HTML content
    animationWindow.loadURL(`data:text/html;charset=utf-8,${encodeURIComponent(animationHTML)}`);

    // Handle window close
    animationWindow.on('closed', () => {
        animationWindow = null;
    });

    // Uncomment to debug animation window
    // animationWindow.webContents.openDevTools({ mode: 'detach' });
}
