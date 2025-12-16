import sys
import os
import io

# --- 1. SILENCE NOISE (Server Stability) ---
class DevNull:
    def write(self, msg): pass
    def flush(self): pass

original_stdout = sys.stdout
sys.stdout = DevNull()
sys.stderr = DevNull()

# --- 2. IMPORTS ---
import warnings
warnings.filterwarnings("ignore")
import pickle
import re
import string
import json
from urllib.parse import urlparse

try:
    import requests
    from bs4 import BeautifulSoup
    from duckduckgo_search import DDGS
    # --- NEW: Translator Library ---
    from deep_translator import GoogleTranslator
except ImportError:
    sys.stdout = original_stdout
    print(json.dumps({"error": "Missing libraries. Run: pip install requests beautifulsoup4 duckduckgo-search deep-translator"}))
    sys.exit(1)

# --- 3. HELPER: PRINT CLEAN JSON ---
def print_json(data):
    sys.stdout = original_stdout
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    print(json.dumps(data))
    sys.exit(0)

# --- 4. LOAD AI MODEL ---
try:
    with open('model.pkl', 'rb') as f: model = pickle.load(f)
    with open('vectorizer.pkl', 'rb') as f: vectorizer = pickle.load(f)
except:
    print_json({"error": "Model files missing. Run train_model.py first."})

# --- 5. CONFIGURATION ---
TRUSTED_DOMAINS = [
    "bbc.com", "cnn.com", "reuters.com", "apnews.com", "npr.org",
    "nytimes.com", "washingtonpost.com", "wsj.com", "theguardian.com",
    "aljazeera.com", "bloomberg.com", "cnbc.com", "forbes.com",
    "aboutamazon.com", "ndtv.com", "indiatoday.in", "thehindu.com", 
    "timesofindia.indiatimes.com", "hindustantimes.com", "indianexpress.com", 
    "news18.com", "firstpost.com", "business-standard.com", "livemint.com"
]

def wordopt(text):
    text = str(text).lower()
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'[%s]' % re.escape(string.punctuation), '', text)
    text = re.sub(r'\n', '', text)
    text = re.sub(r'\w*\d\w*', '', text)
    return text

# --- NEW: TRANSLATION FUNCTION ---
def translate_content(text):
    """
    Translates any language to English using Google Translate.
    """
    if not text or len(text) < 3: return text
    
    try:
        # Limit to 4500 chars to avoid API limits (enough for accurate prediction)
        text_chunk = text[:4500] 
        translator = GoogleTranslator(source='auto', target='en')
        translated_text = translator.translate(text_chunk)
        return translated_text
    except Exception:
        return text # Return original if translation fails

def scrape_url(url):
    """ ROBUST SCRAPER + META FALLBACK """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Upgrade-Insecure-Requests': '1',
    }
    try:
        session = requests.Session()
        response = session.get(url, headers=headers, timeout=10, verify=False)
        if response.status_code != 200: return None, None
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Get Headline
        headline = ""
        if soup.h1: headline = soup.h1.get_text().strip()
        if not headline and soup.title: headline = soup.title.string.strip()
            
        # Clean junk
        for tag in soup(["script", "style", "nav", "footer", "header", "form", "iframe", "ads"]):
            tag.extract()
            
        # Get Text (Paragraphs)
        paragraphs = soup.find_all('p')
        text_content = " ".join([p.get_text().strip() for p in paragraphs if len(p.get_text()) > 20])
        
        # Meta Fallback
        if len(text_content) < 100:
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                text_content += " " + meta_desc.get('content').strip()
            og_desc = soup.find('meta', attrs={'property': 'og:description'})
            if og_desc and og_desc.get('content'):
                text_content += " " + og_desc.get('content').strip()

        if len(text_content) < 50:
             text_content = soup.get_text(separator=' ', strip=True)

        return headline, text_content
    except:
        return None, None

def get_domain(url):
    try:
        domain = urlparse(url).netloc.lower()
        if domain.startswith("www."): domain = domain[4:]
        return domain
    except: return None

def is_trusted_source(domain):
    if not domain: return None
    trusted_endings = (".gov", ".gov.in", ".gov.uk", ".gov.au", ".mil", ".int")
    if domain.endswith(trusted_endings): return "Government/International Source"
    
    for trusted in TRUSTED_DOMAINS:
        if domain == trusted or domain.endswith("." + trusted): return trusted
    return None

def verify_by_consensus(title, original_domain=None):
    """
    CROSS-REFERENCE CHECK:
    Searches for the headline and counts how many *other* trusted sources are reporting it.
    """
    if not title or len(title) < 5: return False, ""
    
    try:
        # Search DuckDuckGo (Silent Mode)
        results = DDGS().text(title, max_results=8)
        if not results: return False, ""

        confirming_sources = []
        
        for res in results:
            link = res.get('href', '')
            res_domain = get_domain(link)
            
            # Skip if it's the same site we are checking (no self-confirmation)
            if original_domain and res_domain == original_domain:
                continue
                
            # If the result is from a trusted list
            if is_trusted_source(res_domain):
                confirming_sources.append(res_domain)

        # Remove duplicates
        confirming_sources = list(set(confirming_sources))
        
        if len(confirming_sources) >= 1:
            sources_str = ", ".join(confirming_sources[:2])
            return True, f"(Confirmed by {len(confirming_sources)} other sources: {sources_str})"
            
        return False, ""
    except:
        return False, ""

# --- MAIN EXECUTION ---
if len(sys.argv) > 1:
    input_data = sys.argv[1]
    is_url = input_data.startswith("http")
    
    article_title = ""
    text_to_analyze = input_data
    domain = None
    trusted_status = None

    # 1. SCRAPING & DOMAIN CHECK
    if is_url:
        domain = get_domain(input_data)
        trusted_status = is_trusted_source(domain)
        
        article_title, scraped_text = scrape_url(input_data)
        
        if not scraped_text or len(scraped_text) < 50:
            if trusted_status:
                # If trusted but blocked, we assume real but warn
                 print_json({
                    "prediction": "REAL", 
                    "confidence": 100.0, 
                    "verification": f"(Trusted Source: {trusted_status} - Content Hidden)"
                })
            else:
                print_json({"error": "Page has no readable text (likely blocked or video)."})
        
        text_to_analyze = scraped_text
    else:
        # Use first 10 words as title for consensus check
        article_title = " ".join(input_data.split()[:12])

    # --- NEW: TRANSLATE BEFORE PREDICTION ---
    try:
        text_to_analyze = translate_content(text_to_analyze)
        # If we scraped a URL, we also want to translate the title 
        # so we can search for English consensus
        if is_url and article_title:
             article_title = translate_content(article_title)
    except:
        pass # If translation fails, proceed with original text

    # 2. AI PREDICTION
    try:
        cleaned = wordopt(text_to_analyze)
        vec_text = vectorizer.transform([cleaned])
        
        if vec_text.nnz == 0:
            print_json({"error": "No valid text found to analyze."})

        probs = model.predict_proba(vec_text)[0]
        fake_prob = probs[1]
        
        # Default AI Opinion
        if fake_prob > 0.5:
            prediction = "FAKE"
            confidence = fake_prob * 100
        else:
            prediction = "REAL"
            confidence = (1 - fake_prob) * 100

        # 3. VERIFICATION & OVERRIDE LOGIC
        verification_msg = ""
        is_consensus, consensus_msg = False, ""
        
        if article_title:
            is_consensus, consensus_msg = verify_by_consensus(article_title, domain)

        # SCENARIO A: It is a Trusted Source
        if trusted_status:
            prediction = "REAL"
            confidence = 100.0
            if is_consensus:
                verification_msg = f"(Verified: Trusted Source + Media Consensus)"
            else:
                verification_msg = f"(Trusted Source: {trusted_status} - Single Report)"
        
        # SCENARIO B: Unknown Source, but Major Outlets Confirm it
        elif is_consensus:
            prediction = "REAL"
            confidence = 98.0 # High confidence due to consensus
            verification_msg = consensus_msg
            
        # SCENARIO C: Fake Prediction + No Consensus
        elif prediction == "FAKE":
            verification_msg = "(Unverified by Major Sources)"

        print_json({
            "prediction": prediction, 
            "confidence": round(confidence, 1), 
            "verification": verification_msg
        })

    except Exception as e:
        print_json({"error": f"Analysis Error: {str(e)}"})
else:
    print_json({"error": "No input received"})