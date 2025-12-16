document.getElementById('check-btn').addEventListener('click', async () => {
    // --- 1. GET ELEMENTS ---
    const inputField = document.getElementById('news-input');
    const resultCard = document.getElementById('result-card');
    const btnText = document.querySelector('.btn-text');
    const spinner = document.getElementById('loading-spinner');
    
    // Buttons
    const checkBtn = document.getElementById('check-btn');
    const clearBtn = document.getElementById('clear-btn');
    
    // UI Elements (Card Content)
    const predictionText = document.getElementById('prediction-text');
    const confidenceSection = document.querySelector('.confidence-section'); // Select entire section
    const confidenceValue = document.getElementById('confidence-value');
    const progressFill = document.getElementById('progress-fill');
    const verificationContainer = document.getElementById('verification-container');
    const emojiIcon = document.getElementById('emoji-icon');

    const text = inputField.value;

    if (!text) {
        alert("Please enter a URL or text to check.");
        return;
    }

    // --- 2. RESET UI STATE (Clean slate) ---
    btnText.textContent = "Analyzing...";
    spinner.style.display = "block";
    resultCard.style.display = "none";
    checkBtn.disabled = true;
    
    // Reset internal values to prevent "ghost" data
    confidenceSection.style.display = "block"; // Default to visible
    verificationContainer.innerHTML = "";
    progressFill.style.width = "0%";

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });

        const data = await response.json();

        // --- 3. STOP LOADING ---
        spinner.style.display = "none";
        checkBtn.disabled = false;

        // --- 4. HANDLE ERROR CASE ---
        if (data.error) {
            // Restore "Analyze" button text
            btnText.textContent = "Analyze Veracity";
            
            // Show Error in Card
            resultCard.style.display = "block";
            resultCard.style.borderLeftColor = "var(--danger)";
            
            predictionText.textContent = "ERROR";
            predictionText.style.color = "var(--danger)";
            emojiIcon.textContent = "⚠️";
            
            // HIDE the confidence bar & verification badge for errors
            confidenceSection.style.display = "none";
            verificationContainer.innerHTML = `<p style="color: #ef4444; margin-top: 10px;">${data.error}</p>`;
            
            // Keep "Analyze" button visible so they can retry
            checkBtn.style.display = "flex";
            clearBtn.style.display = "none";
            return;
        }

        // --- 5. HANDLE SUCCESS CASE ---
        btnText.textContent = "Analyze Veracity";
        
        // Show Result & Swap Buttons
        resultCard.style.display = "block"; 
        checkBtn.style.display = "none"; // Hide Analyze
        clearBtn.style.display = "flex"; // Show Clear

        // Update Card Content
        const isReal = data.prediction === "REAL";
        const color = isReal ? "var(--success)" : "var(--danger)";
        
        predictionText.textContent = isReal ? "LIKELY REAL" : "LIKELY FAKE";
        predictionText.style.color = color;
        emojiIcon.textContent = isReal ? "✅" : "⚠️";
        resultCard.style.borderLeftColor = color;

        // Animate Confidence Bar
        confidenceSection.style.display = "block"; // Ensure it's visible
        confidenceValue.textContent = `${data.confidence}%`;
        progressFill.style.width = "0%";
        progressFill.style.backgroundColor = color;
        
        setTimeout(() => {
            progressFill.style.width = `${data.confidence}%`;
        }, 100);

        // Verification Badge
        verificationContainer.innerHTML = "";
        if (data.verification) {
            const bg = isReal ? "#10b981" : "#ef4444";
            const text = "#ffffff";

            verificationContainer.innerHTML = `
                <div class="verification-box" style="background-color: ${bg}; color: ${text}; border: none; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);">
                    <span style="font-size: 1.2rem;">${isReal ? '🛡️' : '🚫'}</span>
                    <span style="font-weight: 700;">${data.verification}</span>
                </div>
            `;
        }

    } catch (error) {
        console.error("Error:", error);
        btnText.textContent = "Analyze Veracity";
        spinner.style.display = "none";
        checkBtn.disabled = false;
        alert("Server error. Ensure node server.js is running.");
    }
});

// --- CLEAR BUTTON LOGIC ---
document.getElementById('clear-btn').addEventListener('click', () => {
    document.getElementById('news-input').value = "";
    document.getElementById('result-card').style.display = "none";
    document.getElementById('clear-btn').style.display = "none";
    document.getElementById('check-btn').style.display = "flex";
});