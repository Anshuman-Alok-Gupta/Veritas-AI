const express = require('express');
const bodyParser = require('body-parser');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const app = express();
const port = process.env.PORT || 3000;

app.use(bodyParser.json());
app.use(express.static('public'));

const CACHE_FILE = path.join(__dirname, 'cache.json');

// --- CACHE HELPER FUNCTIONS ---
function loadCache() {
    try {
        if (!fs.existsSync(CACHE_FILE)) {
            fs.writeFileSync(CACHE_FILE, '{}');
            return {};
        }
        return JSON.parse(fs.readFileSync(CACHE_FILE));
    } catch (err) {
        return {};
    }
}

function saveCache(url, result) {
    try {
        const cache = loadCache();
        cache[url] = result;
        fs.writeFileSync(CACHE_FILE, JSON.stringify(cache, null, 2));
    } catch (err) {
        console.error("Cache Write Error:", err);
    }
}

// --- API ENDPOINT ---
app.post('/predict', (req, res) => {
    const text = req.body.text;
    if (!text) return res.status(400).json({ error: 'No text provided' });

    // 1. Check Cache
    if (text.startsWith("http")) {
        const cache = loadCache();
        if (cache[text]) {
            return res.json(cache[text]);
        }
    }

    // 2. Run Python
    const pythonProcess = spawn('python', ['predict.py', text]);

    let dataString = '';
    let errorString = '';

    pythonProcess.stdout.on('data', (data) => dataString += data.toString());
    pythonProcess.stderr.on('data', (data) => errorString += data.toString());

    pythonProcess.on('error', (err) => {
        res.status(500).json({ error: "Server cannot find Python. Is it installed?" });
    });

    pythonProcess.on('close', (code) => {
        if (code !== 0) {
            return res.status(500).json({ error: "Analysis failed." });
        }

        try {
            const result = JSON.parse(dataString);
            
            // Save to Cache if valid URL
            if (text.startsWith("http") && !result.error) {
                saveCache(text, result);
            }

            res.json(result);
        } catch (e) {
            res.status(500).json({ error: "Invalid response from AI model." });
        }
    });
});

app.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});