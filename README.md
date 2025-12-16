# 🛡️ Veritas AI - Global Fake News Verification System

![Project Status](https://img.shields.io/badge/Status-Production_Ready-success)
![Tech Stack](https://img.shields.io/badge/Stack-Node.js_|_Python_|_Docker-blue)
![AI Model](https://img.shields.io/badge/AI-Logistic_Regression_w/_TF--IDF-orange)
![License](https://img.shields.io/badge/License-MIT-green)

**Veritas AI** is a robust, full-stack application designed to combat misinformation in the digital age. Unlike standard classifiers that rely solely on static text analysis, Veritas utilizes a **Hybrid Architecture** combining Machine Learning with **Real-Time Media Consensus checks**.

It supports **Universal Language Translation**, allowing it to verify news in Hindi, French, Spanish, or any other language by translating it before analysis.

---

## 🚀 Key Features

### 🧠 1. Hybrid Verification Engine
* **Layer 1 (The AI Brain):** A Logistic Regression model trained on **70,000+ articles** (WELFake + Kaggle Datasets) using TF-IDF vectorization (30k features).
* **Layer 2 (Consensus Check):** Automatically searches the web (via DuckDuckGo) to see if major trusted news outlets (BBC, Reuters, Times of India, etc.) are reporting the same story.
* **Dispute Detection:** Scans headlines for words like "Fake," "Debunked," or "Hoax" to catch legitimate sources correcting a false story.

### 🌍 2. Global Language Support
* Integrated **Auto-Translation**.
* Users can input news in **Regional Languages** (Hindi, Marathi, etc.).
* The system translates content to English, analyzes it, and verifies it against global news indices.

### 🛡️ 3. Robust Web Scraping
* **Stealth Mode:** Bypasses basic bot protections using custom headers.
* **Meta Fallback:** If a news page (like a video link) has no body text, the scraper intelligently extracts the `<meta description>` or OpenGraph tags to perform the analysis.

### ⚡ 4. High-Performance Architecture
* **Node.js Backend:** Handles API requests and orchestration.
* **Python Sub-Process:** Executes the heavy AI logic only when needed.
* **Dockerized:** Fully containerized environment ensuring Node and Python run seamlessly together in the cloud.

---

## 🛠️ Tech Stack

* **Frontend:** HTML5, CSS3 (Cyberpunk/Dark UI), Vanilla JS
* **Backend:** Node.js, Express.js
* **AI/ML:** Python 3.9, Scikit-Learn, Pandas, NumPy
* **NLP:** TfidfVectorizer, Deep-Translator
* **Scraping:** BeautifulSoup4, Requests
* **Search:** DuckDuckGo Search API
* **Deployment:** Docker, Render

---
## CHECK IT OUT AT : https://veritas-ai-1744.onrender.com/


