# ava_complete_final.py
# AVA - Level 1 & Level 2 Fully Complete
# All file types • Auto summary files • Study mode • Personal memory • Safe & Private

import sqlite3
import os
import re
import json
import urllib.request
import urllib.parse
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from pathlib import Path
from math import log, exp
import random
import math
import sys
import ast

# Level 9: Optional Voice Dependencies
try:
    import vosk
    import pyaudio
    import pyttsx3
    VOICE_READY = True
except ImportError:
    VOICE_READY = False

TIME_COLUMN = 'id'
PENDING_WIKI = {'data': None}

# Safety Settings
CONFIRM_INTERNET = True
INTERNET_ALLOWED = True
PRIVACY_REMINDER = True
VOICE_MODE = False

# ------------------- Database Setup -------------------
def init_db():
    global TIME_COLUMN
    db_path = 'ava_memory.db'
    db_exists = os.path.exists(db_path)
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # Original tables
    c.execute('''CREATE TABLE IF NOT EXISTS facts (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 key TEXT UNIQUE,
                 value TEXT,
                 importance REAL DEFAULT 1.0,
                 access_count INTEGER DEFAULT 0,
                 last_accessed TEXT DEFAULT CURRENT_TIMESTAMP,
                 created_at TEXT DEFAULT CURRENT_TIMESTAMP
                 )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS notes (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 topic TEXT UNIQUE NOT NULL,
                 content TEXT NOT NULL,
                 source TEXT,
                 tags TEXT,
                 learned_at TEXT DEFAULT CURRENT_TIMESTAMP,
                 is_researched INTEGER DEFAULT 0,
                 importance REAL DEFAULT 1.0,
                 is_pinned INTEGER DEFAULT 0,
                 access_count INTEGER DEFAULT 0,
                 last_accessed TEXT DEFAULT CURRENT_TIMESTAMP
                 )''')
    
    # Level 2 Tables
    c.execute('''CREATE TABLE IF NOT EXISTS versions (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 note_id INTEGER,
                 content TEXT,
                 timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                 FOREIGN KEY(note_id) REFERENCES notes(id)
                 )''')

    c.execute('''CREATE TABLE IF NOT EXISTS links (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 source_id INTEGER,
                 target_id INTEGER,
                 link_type TEXT,
                 FOREIGN KEY(source_id) REFERENCES notes(id),
                 FOREIGN KEY(target_id) REFERENCES notes(id)
                 )''')

    c.execute('''CREATE TABLE IF NOT EXISTS collections (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT UNIQUE,
                 note_ids TEXT
                 )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS study_logs (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 note_id INTEGER,
                 duration INTEGER DEFAULT 0,
                 timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                 FOREIGN KEY(note_id) REFERENCES notes(id)
                 )''')
    
    # Level 7: Autonomy & Optimization
    c.execute('''CREATE TABLE IF NOT EXISTS reminders 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT, due_at TEXT, status TEXT DEFAULT 'PENDING')''')
    
    # Priority Optimization: Flag for cold storage
    c.execute("PRAGMA table_info(notes)")
    cols = [col[1] for col in c.fetchall()]
    if 'is_cold' not in cols:
        c.execute("ALTER TABLE notes ADD COLUMN is_cold INTEGER DEFAULT 0")
    
    # Level 6: Reasoning & Decision System
    c.execute('''CREATE TABLE IF NOT EXISTS rules 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT, prerequisite TEXT, constraint_type TEXT)''')
    
    # Check if links table needs relation_type column
    c.execute("PRAGMA table_info(links)")
    cols = [col[1] for col in c.fetchall()]
    if 'relation_type' not in cols:
        c.execute("ALTER TABLE links ADD COLUMN relation_type TEXT DEFAULT 'RELATED'")

    c.execute('''CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
                 topic, content, source, tags, tokenize='unicode61'
                 )''')
    
    # Run maintenance
    decay_memory(conn)
    train_neural_engine()
    
    c.execute("PRAGMA table_info(facts)")
    if 'created_at' in [row[1] for row in c.fetchall()]:
        TIME_COLUMN = 'created_at'
    
    status = "Loaded" if db_exists else "Created"
    print(f"{status} ava_memory.db — Level 3 Memory Online")
    if PRIVACY_REMINDER:
        print("PRIVACY: All data stays local. Memory decay active for unpinned topics.")
    
    conn.commit()
    return conn

# ------------------- Level 9: Voice Intelligence -------------------
class VoiceManager:
    def __init__(self, model_path="model"):
        self.enabled = False
        self.stt_model = None
        self.tts_engine = None
        
        if not VOICE_READY:
            return

        try:
            # TTS Setup
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)
            
            # STT Setup
            if os.path.exists(model_path):
                self.stt_model = vosk.Model(model_path)
        except Exception as e:
            print(f"Voice Init Error: {e}")

    def speak(self, text):
        if not self.tts_engine: return
        # Strip markdown/formatting for cleaner speech
        clean = re.sub(r'[*_#`\[\]]', '', text)
        self.tts_engine.say(clean)
        self.tts_engine.runAndWait()

    def listen(self):
        if not self.stt_model:
            print("AVA: Vosk model not found in 'model/' directory.")
            return None
        
        try:
            p = pyaudio.PyAudio()
            stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
            stream.start_stream()
            
            rec = vosk.KaldiRecognizer(self.stt_model, 16000)
            print("AVA: Listening... (Speak now)")
            
            while True:
                data = stream.read(4000, exception_on_overflow=False)
                if len(data) == 0: break
                if rec.AcceptWaveform(data):
                    res = json.loads(rec.Result())
                    text = res.get("text", "")
                    if text:
                        print(f"You (Voice): {text}")
                        return text
            
            stream.stop_stream()
            stream.close()
            p.terminate()
        except Exception as e:
            print(f"Listen Error: {e}")
        return None

V_MANAGER = VoiceManager()

# ------------------- Level 7/8: Optimization Tools -------------------
class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}
        self.order = []

    def get(self, key):
        if key in self.cache:
            self.order.remove(key)
            self.order.append(key)
            return self.cache[key]
        return None

    def put(self, key, value):
        if key in self.cache:
            self.order.remove(key)
        elif len(self.cache) >= self.capacity:
            oldest = self.order.pop(0)
            del self.cache[oldest]
        self.cache[key] = value
        self.order.append(key)

SEARCH_CACHE = LRUCache(capacity=50)

# ------------------- Level 4: Neural Engine (Native) -------------------
class NeuralIntent:
    def __init__(self, vocab_size=100, hidden_size=20, output_size=4):
        # Weights (Initialized with small random values)
        random.seed(42)
        # Level 7: Quantization (Store weights as list of floats, but pack/unpack for storage simulation)
        self.w1 = [[random.uniform(-0.1, 0.1) for _ in range(vocab_size)] for _ in range(hidden_size)]
        self.b1 = [0.0 for _ in range(hidden_size)]
        self.w2 = [[random.uniform(-0.1, 0.1) for _ in range(hidden_size)] for _ in range(output_size)]
        self.b2 = [0.0 for _ in range(output_size)]
        self.categories = ['STUDY', 'MEMORY', 'SEARCH', 'HISTORY']

    def quantize(self):
        """Simulate float16 quantization to optimize memory."""
        import struct
        # Logic: Convert 32-bit floats to 16-bit half-precision and back to simulate memory savings
        def q(val): 
            try: return struct.unpack('H', struct.pack('e', val))[0] # to uint16
            except: return val
        def deq(val):
            try: return struct.unpack('e', struct.pack('H', val))[0] # back to float
            except: return val
        
        # In a real system we'd store the bytes. Here we simulate the precision loss.
        self.w1 = [[deq(q(v)) for v in row] for row in self.w1]
        self.w2 = [[deq(q(v)) for v in row] for row in self.w2]
        return "Applied 16-bit Quantization to Neural Weights."

    def relu(self, x): return [max(0, i) for i in x]
    
    def softmax(self, x):
        e_x = [math.exp(i) for i in x]
        sum_e = sum(e_x)
        return [i / sum_e for i in e_x]

    def forward(self, input_vec):
        # Hidden layer
        h = [sum(input_vec[j] * self.w1[i][j] for j in range(len(input_vec))) + self.b1[i] for i in range(len(self.w1))]
        h_relu = self.relu(h)
        # Output layer
        out = [sum(h_relu[j] * self.w2[i][j] for j in range(len(h_relu))) + self.b2[i] for i in range(len(self.w2))]
        return self.softmax(out)

    def train(self, data, vocab, epochs=100, lr=0.1):
        for _ in range(epochs):
            for text, target_cat in data:
                words = re.findall(r'\w+', text.lower())
                input_vec = [1 if word in words else 0 for word in vocab]
                target = [1.0 if cat == target_cat else 0.0 for cat in self.categories]
                
                # Forward
                h = [sum(input_vec[j] * self.w1[i][j] for j in range(len(input_vec))) + self.b1[i] for i in range(len(self.w1))]
                h_relu = self.relu(h)
                out = [sum(h_relu[j] * self.w2[i][j] for j in range(len(h_relu))) + self.b2[i] for i in range(len(self.w2))]
                probs = self.softmax(out)
                
                # Backprop (Very simple SGD)
                # Output layer error
                out_error = [probs[i] - target[i] for i in range(len(target))]
                for i in range(len(self.w2)):
                    for j in range(len(self.w2[0])):
                        self.w2[i][j] -= lr * out_error[i] * h_relu[j]
                    self.b2[i] -= lr * out_error[i]
                
                # Hidden layer error
                h_error = [sum(out_error[k] * self.w2[k][i] for k in range(len(self.w2))) * (1 if h[i] > 0 else 0) for i in range(len(h))]
                for i in range(len(self.w1)):
                    for j in range(len(self.w1[0])):
                        self.w1[i][j] -= lr * h_error[i] * input_vec[j]
                    self.b1[i] -= lr * h_error[i]

    def classify(self, text, vocab):
        words = re.findall(r'\w+', text.lower())
        input_vec = [1 if word in words else 0 for word in vocab]
        if sum(input_vec) == 0: return None
        probs = self.forward(input_vec)
        idx = probs.index(max(probs))
        return self.categories[idx], probs[idx]

# Global Neural Instances
INTENT_VOCAB = ['study', 'learn', 'read', 'what', 'who', 'remember', 'recall', 'fact', 'find', 'search', 'look', 'history', 'timeline', 'past', 'diff', 'compare', 'notes', 'knowledge', 'tell', 'show', 'explain', 'about', 'describe']
N_INTENT = NeuralIntent(vocab_size=len(INTENT_VOCAB))

def train_neural_engine():
    data = [
        ("study physics", "STUDY"), ("learn about chemistry", "STUDY"), ("read notes on math", "STUDY"),
        ("tell me about science", "STUDY"), ("explain relativity", "STUDY"), ("show notes", "STUDY"),
        ("remember my birthday", "MEMORY"), ("recall my address", "MEMORY"), ("what is my phone", "MEMORY"),
        ("store this fact", "MEMORY"),
        ("find quantum theory", "SEARCH"), ("search for relativity", "SEARCH"), ("look up gravity", "SEARCH"),
        ("describe black holes", "SEARCH"),
        ("show timeline", "HISTORY"), ("recent history", "HISTORY"), ("diff versions", "HISTORY"), ("compare notes", "HISTORY"),
        ("past updates", "HISTORY")
    ]
    N_INTENT.train(data, INTENT_VOCAB, epochs=200)

# ------------------- Level 3: Memory Decay -------------------
def decay_memory(conn):
    c = conn.cursor()
    # Simple decay: importance drops by 0.01 for every day since last access
    # but only for unpinned notes.
    c.execute("""
        UPDATE notes 
        SET importance = MAX(0.1, importance - (JULIANDAY('now') - JULIANDAY(last_accessed)) * 0.01)
        WHERE is_pinned = 0
    """)
    c.execute("""
        UPDATE facts 
        SET importance = MAX(0.1, importance - (JULIANDAY('now') - JULIANDAY(last_accessed)) * 0.005)
    """)
    conn.commit()

# ------------------- Full Text Extraction -------------------
def extract_text(filepath):
    path = Path(filepath)
    if not path.exists():
        return None, None, "File not found."
    
    ext = path.suffix.lower()
    
    try:
        if ext in ['.txt', '.md', '.srt', '.vtt', '.py', '.log']:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read(), ext, None
        
        elif ext == '.pdf':
            text = ""
            with open(path, 'rb') as f:
                raw = f.read()
            streams = re.findall(br'stream(.*?)endstream', raw, re.DOTALL)
            for stream in streams:
                try:
                    decoded = stream.decode('utf-8', errors='ignore')
                    cleaned = re.sub(r'\s+', ' ', decoded)
                    text += cleaned + " "
                except:
                    continue
            return re.sub(r'\s+', ' ', text).strip(), ext, None
        
        elif ext == '.docx':
            text_parts = []
            with zipfile.ZipFile(path) as z:
                with z.open('word/document.xml') as f:
                    tree = ET.parse(f)
                    root = tree.getroot()
                    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                    for paragraph in root.iterfind('.//w:p', ns):
                        texts = [node.text for node in paragraph.iterfind('.//w:t', ns) if node.text]
                        if texts:
                            text_parts.append(''.join(texts))
            return '\n\n'.join(text_parts), ext, None
    
        elif ext in ['.png', '.jpg', '.jpeg', '.svg']:
            return extract_image_text(path), ext, None
    
    except Exception as e:
        return None, ext, f"Error reading file: {e}"
    
    return None, ext, "Unsupported or empty file."

def extract_image_text(path):
    """Pseudo-OCR: Extracts text from SVG nodes and image metadata."""
    ext = path.suffix.lower()
    text = f"[PSEUDO-OCR: {path.name}]\n"
    
    try:
        if ext == '.svg':
            # Parse SVG XML for <text> and <tspan> nodes
            with open(path, 'r', encoding='utf-8') as f:
                root = ET.fromstring(f.read())
                # SVG namespaces can be complex, use blind search for 'text'
                for node in root.iter():
                    if 'text' in node.tag or 'tspan' in node.tag:
                        if node.text: text += node.text + " "
        else:
            # Simple Metadata/XMP Extraction via string search (Zero-dependency)
            with open(path, 'rb') as f:
                raw = f.read(50000) # Read first 50KB for metadata
                # Look for common XMP/IPTC/EXIF strings
                found = re.findall(rb'([a-zA-Z0-9\s]{5,20})', raw)
                metadata_words = [w.decode(errors='ignore') for w in found if len(w) > 5]
                text += "METADATA: " + " ".join(set(metadata_words[:20]))
                
        return text.strip()
    except:
        return f"[OCR ERROR: Could not parse {path.name}]"

# ------------------- Multi-Level Intelligence -------------------
def summarize_text(text, bullet=True, level='basic'):
    # Detect double-newlines for paragraph analysis
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    if level == 'sections' and len(paragraphs) > 1:
        return summarize_sections(paragraphs)

    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip() and len(s) > 15]
    if len(sentences) <= 3:
        return "\n".join(sentences)
    
    words = re.findall(r'\w+', text.lower())
    freq = Counter(words)
    total = len(words) or 1
    stop = set('the a an and or but in on at to for of with by is was are were be this that these those i you he she it we they'.split())
    
    # Sentence Ranking with Term Frequency
    scores = []
    for sent in sentences:
        sw = re.findall(r'\w+', sent.lower())
        if not sw: continue
        score = sum((sw.count(w)/len(sw)) * log(total/(1+freq.get(w,0))) for w in set(sw) if w not in stop)
        scores.append((score / len(sw), sent))
    
    scores.sort(reverse=True)
    keep = max(3, int(len(sentences) * 0.3))
    top = [s for _, s in scores[:keep]]
    
    summary = []
    used = set()
    for s in sentences:
        if s in top and s not in used:
            summary.append(s)
            used.add(s)
            if len(summary) >= keep: break
    
    if bullet:
        return "Key points:\n" + "\n".join(f"• {s}" for s in summary)
    return "\n\n".join(summary)

def summarize_sections(paragraphs):
    section_summary = []
    for i, p in enumerate(paragraphs[:5]): # Summary of first 5 paragraphs
        sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', p) if s.strip()]
        if sents:
            section_summary.append(f"Section {i+1}: {sents[0]}")
    return "Section-wise Overview:\n" + "\n".join(section_summary)

def extract_math(text):
    # Expanded for Level 5: LaTeX and Unicode math symbols
    formulas = re.findall(r"\$[^$]+\$|\\begin\{equation\}.*?\\end\{equation\}|[a-zA-Z0-9\s]+[\+\-\*\/=][a-zA-Z0-9\s\+\-\*\/=]+", text, re.DOTALL)
    # Unicode symbol detection: ∑, ∫, Δ, β, θ, π, ∞, etc.
    symbols = re.findall(r"[\u2211\u222B\u0394\u03B2\u03B8\u03C0\u221E\u2248\u2264\u2265\u00B1]", text)
    return list(set(formulas + symbols))

def extract_definitions(text):
    # Match patterns like "Term is defined as..." or "Term refers to..."
    patterns = [
        r'([A-Z][a-z\s]+)\s+is\s+(defined\s+as|referred\s+to\s+as|a\s+type\s+of)\s+([^.!?]+)',
        r'([A-Z][a-z\s]+)\s+refers\s+to\s+([^.!?]+)'
    ]
    defs = []
    for p in patterns:
        matches = re.findall(p, text, re.I)
        for m in matches:
            term = m[0].strip()
            desc = m[-1].strip()
            defs.append(f"{term}: {desc}")
    return list(set(defs))

def parse_transcript(content):
    # Support for SRT/VTT format
    blocks = re.findall(r"(\d{2}:\d{2}:\d{2}[\.,]\d{3}) --> (\d{2}:\d{2}:\d{2}[\.,]\d{3})\n(.*?)(?=\n\n|\Z)", content, re.DOTALL)
    if not blocks: return content, []
    
    clean_text = []
    timestamps = []
    for start, end, text in blocks:
        clean_line = " ".join(text.replace("\n", " ").split())
        clean_text.append(clean_line)
        timestamps.append((start, clean_line))
    
    return " ".join(clean_text), timestamps

def parse_code(content, filename):
    if not filename.endswith(".py"): return content, {}
    try:
        tree = ast.parse(content)
        structure = {"classes": [], "functions": []}
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                structure["classes"].append(node.name)
            elif isinstance(node, ast.FunctionDef):
                structure["functions"].append(node.name)
        
        header = f"# CODE INTELLIGENCE: {filename}\n"
        if structure["classes"]: header += f"CLASSES: {', '.join(structure['classes'])}\n"
        if structure["functions"]: header += f"FUNCTIONS: {', '.join(structure['functions'])}\n"
        return header + "\n" + content, structure
    except:
        return content, {}

def clean_text(text):
    # Basic text cleaning for consistency
    text = re.sub(r'\s+', ' ', text).strip() # Replace multiple spaces/newlines with single space
    return text

def fetch_youtube_transcript(url):
    """Fetch transcript from a YouTube video URL using native urllib."""
    try:
        if "v=" not in url:
            video_id = url.split("/")[-1]
        else:
            video_id = url.split("v=")[1].split("&")[0]
        
        # We try to get the video page to find transcript metadata
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        req = urllib.request.Request(f"https://www.youtube.com/watch?v={video_id}", headers=headers)
        with urllib.request.urlopen(req) as response:
            html = response.read().decode('utf-8')
        
        # Look for the transcript URL in the player response
        # Note: This is a simplified regex-based approach for zero-dependency fetching
        captions_match = re.search(r'"captionTracks":\[(.*?)]', html)
        if not captions_match:
            return None, "No transcript tracks found for this video."
        
        track_info = captions_match.group(1)
        url_match = re.search(r'"baseUrl":"(.*?)"', track_info)
        if not url_match:
            return None, "Format error in caption data."
        
        transcript_url = url_match.group(1).replace("\\u0026", "&")
        
        # Fetch the actual XML transcript
        with urllib.request.urlopen(transcript_url) as response:
            xml_data = response.read().decode('utf-8')
        
        # Parse simple XML (text inside <text> tags)
        # Format: <text start="0" dur="2">Hello</text>
        text_blocks = re.findall(r'<text start="(.*?)" dur=".*?">(.*?)</text>', xml_data)
        
        clean_text = []
        timestamps = []
        for start_sec, text in text_blocks:
            # Convert seconds to HH:MM:SS
            s = float(start_sec)
            ts = f"{int(s//3600):02}:{int((s%3600)//60):02}:{int(s%60):02},000"
            decoded_text = text.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
            clean_text.append(decoded_text)
            timestamps.append((ts, decoded_text))
            
        return " ".join(clean_text), timestamps
    except Exception as e:
        return None, f"Failed to fetch YouTube transcript: {e}"

# ------------------- Learn path + Versioning + Linking -------------------
def learn_path(path_str, conn):
    path = Path(path_str.strip().strip('"\''))
    if not path.exists(): return "Path not found."
    
    files = []
    if path.is_dir():
        for ext in ['.txt', '.md', '.pdf', '.docx', '.srt', '.vtt', '.py', '.log', '.svg', '.jpg', '.png']:
            files.extend(path.rglob(f'*{ext}'))
    else:
        files = [path]
    
    if not files: return "No supported files found."
    
    c = conn.cursor()
    processed = 0
    for file in files:
        raw_content, ext, error = extract_text(file)
        if error: 
            print(f"Error processing {file}: {error}")
            continue
        if not raw_content:
            print(f"Skipping empty file: {file}")
            continue

        content = ""
        topic = file.stem
        source = str(file)
        tags = ""
        
        if ext in ['.txt', '.md', '.pdf', '.docx']:
            content = clean_text(raw_content)
            tags = detect_topics(content)
        elif ext in ['.srt', '.vtt']:
            text_body, timestamps = parse_transcript(raw_content)
            content = text_body # Keep it clean
            tags = "video, transcript, " + topic
            if timestamps: content += "\n\n[TIMESTAMPS]\n" + "\n".join(f"{ts}: {txt[:50]}..." for ts, txt in timestamps[:10])
        elif ext == '.py':
            content, structure = parse_code(raw_content, file.name)
            tags = "code, python, " + topic
            if structure.get("functions"): tags += ", " + ", ".join(structure["functions"][:5])
        elif ext == '.log':
            content = raw_content
            tags = "log, system, error"
        else:
            content = clean_text(raw_content)
            tags = topic # Default tag

        # Versioning: Store old content if it exists
        c.execute("SELECT id, content FROM notes WHERE topic = ?", (topic,))
        existing = c.fetchone()
        if existing:
            note_id, old_content = existing
            if content.strip() != old_content.strip():
                c.execute("INSERT INTO versions (note_id, content) VALUES (?, ?)", (note_id, old_content))
                c.execute("UPDATE notes SET content = ?, source = ?, tags = ?, learned_at = CURRENT_TIMESTAMP WHERE id = ?",
                          (content, source, tags, note_id))
        else:
            # New record
            c.execute("INSERT INTO notes (topic, content, source, tags) VALUES (?, ?, ?, ?)",
                      (topic, content, source, tags))
        
        c.execute("DELETE FROM notes_fts WHERE topic = ?", (topic,))
        c.execute("INSERT INTO notes_fts (topic, content, source, tags) VALUES (?, ?, ?, ?)",
                  (topic, content, source, tags))
        
        # Basic Concept Linking
        link_concepts(topic, tags, conn)
        
        # Create summary file (Level 2 Enhanced)
        summary = summarize_text(content, level='basic')
        formulas = extract_math(content)
        definitions = extract_definitions(content)
        
        summary_path = file.with_suffix('.summary.txt')
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(f"AVA Level 2 Summary: {file.name}\n")
            f.write(f"Source: {source}\n")
            f.write(f"Tags: {tags}\n\n")
            f.write(summary + "\n\n")
            if formulas: f.write("Formulas/Symbols found:\n" + "\n".join(formulas) + "\n\n")
            if definitions: f.write("Definitions found:\n" + "\n".join(definitions) + "\n")
        
        # Level 4: Redundancy Detection
        redundant = detect_redundancy(topic, content, conn)
        if redundant:
            print(f"AVA: Neural Alert — High redundancy detected with topics: {', '.join(redundant)}")
            print("AVA: Consider merging notes to optimize knowledge structure.")
            
        processed += 1
    
    conn.commit()
    return f"Successfully processed {processed} file(s) with version tracking."

def link_concepts(topic, tags, conn):
    c = conn.cursor()
    c.execute("SELECT id FROM notes WHERE topic = ?", (topic,))
    note_id = c.fetchone()[0]
    
    tag_list = [t.strip() for t in tags.split(',')]
    for tag in tag_list:
        c.execute("SELECT id FROM notes WHERE tags LIKE ? AND topic != ?", (f'%{tag}%', topic))
        related = c.fetchall()
        for r_id in related:
            c.execute("INSERT OR IGNORE INTO links (source_id, target_id, link_type) VALUES (?, ?, ?)",
                      (note_id, r_id[0], 'related_tag'))

# ------------------- Level 3: Similarity Matching -------------------
def get_vector(text):
    words = re.findall(r'\w+', text.lower())
    freq = Counter(words)
    total = len(words) or 1
    stop = set('the a an and or but in on at to for of with by is was are were be this that these those i you he she it we they'.split())
    
    # Simple internal TF weighting
    vector = {w: freq[w]/total for w in freq if w not in stop and len(w) > 3}
    return vector

def cosine_similarity(v1, v2):
    common = set(v1.keys()) & set(v2.keys())
    if not common: return 0
    
    num = sum(v1[w] * v2[w] for w in common)
    den1 = sum(v1[w]**2 for w in v1)**0.5
    den2 = sum(v2[w]**2 for w in v2)**0.5
    return num / (den1 * den2)

def get_similar_notes(target_topic, conn, limit=3):
    c = conn.cursor()
    c.execute("SELECT topic, content FROM notes WHERE topic != ?", (target_topic,))
    all_notes = c.fetchall()
    
    c.execute("SELECT content FROM notes WHERE topic = ?", (target_topic,))
    target_res = c.fetchone()
    if not target_res: return []
    
    target_vector = get_vector(target_res[0])
    similarities = []
    
    for topic, content in all_notes:
        sim = cosine_similarity(target_vector, get_vector(content))
        if sim > 0.1:
            similarities.append((sim, topic))
            
    similarities.sort(reverse=True)
    return similarities[:limit]

# ------------------- Level 4: Neural Relevance & Compression -------------------
def neural_rank(query_vec, note_vec, importance, access_count):
    # Combines Vector Similarity with behavioral weights
    cos_sim = cosine_similarity(query_vec, note_vec)
    # Neural-like scoring (Weighted sum)
    # weights: 0.6 sim, 0.3 importance, 0.1 access
    score = (cos_sim * 0.6) + (min(2.0, importance) * 0.15) + (min(50, access_count) * 0.005)
    return score

def detect_redundancy(topic, text, conn):
    c = conn.cursor()
    c.execute("SELECT topic, content FROM notes WHERE topic != ?", (topic,))
    all_notes = c.fetchall()
    current_vec = get_vector(text)
    
    redundant = []
    for t, content in all_notes:
        sim = cosine_similarity(current_vec, get_vector(content))
        if sim > 0.85:
            redundant.append(t)
    return redundant

def merge_topics(topic1, topic2, conn):
    c = conn.cursor()
    c.execute("SELECT content FROM notes WHERE topic = ?", (topic1,))
    t1 = c.fetchone()
    c.execute("SELECT content, id FROM notes WHERE topic = ?", (topic2,))
    t2 = c.fetchone()
    
    if not t1 or not t2: return "One or both topics not found."
    
    new_content = t1[0] + "\n\n--- MERGED CONTENT ---\n\n" + t2[0]
    c.execute("UPDATE notes SET content = ? WHERE topic = ?", (new_content, topic1))
    c.execute("DELETE FROM notes WHERE id = ?", (t2[1],))
    c.execute("DELETE FROM notes_fts WHERE topic = ?", (topic2,))
    conn.commit()
    return f"Merged '{topic2}' into '{topic1}'. Storage optimized."

def predict_next_topic(note_id, conn):
    c = conn.cursor()
    # Find most common sequence: What do users study after this note_id?
    c.execute("""
        SELECT n.topic, COUNT(*) as frequency
        FROM study_logs s1
        JOIN study_logs s2 ON s2.id = s1.id + 1
        JOIN notes n ON n.id = s2.note_id
        WHERE s1.note_id = ?
        GROUP BY n.topic
        ORDER BY frequency DESC LIMIT 1
    """, (note_id,))
    res = c.fetchone()
    return res[0] if res else None

# ------------------- Topic Detection -------------------
def detect_topics(text):
    words = re.findall(r'\w+', text.lower())
    freq = Counter(words)
    total = len(words) or 1
    stop = set('the a an and or but in on at to for of with by is was are were be this that these those i you he she it we they'.split())
    
    scores = {w: (freq[w]/total) * log(total/(1+freq[w])) for w in freq if w not in stop and len(w) > 3}
    top = sorted(scores, key=scores.get, reverse=True)[:8]
    return ', '.join(top)

# ------------------- Level 4: Neural Search -------------------
def search_notes(query, conn):
    cached = SEARCH_CACHE.get(query)
    if cached: return cached + " [CACHED RESULT]"
    
    c = conn.cursor()
    # 1. FTS Search first with JOIN to get behavioral metrics
    c.execute("""
        SELECT n.topic, n.content, n.importance, n.access_count, n.tags 
        FROM notes_fts f
        JOIN notes n ON n.id = f.rowid
        WHERE notes_fts MATCH ?
    """, (query,))
    results = c.fetchall()
    
    if not results:
        # Fallback to simple LIKE
        c.execute("SELECT topic, content, importance, access_count, tags FROM notes WHERE topic LIKE ? OR content LIKE ?", (f'%{query}%', f'%{query}%'))
        results = c.fetchall()

    if not results: return "No matches found."

    query_vec = get_vector(query)
    ranked = []
    for topic, content, imp, acc, tags in results:
        note_vec = get_vector(content)
        score = neural_rank(query_vec, note_vec, imp, acc)
        ranked.append((score, topic, tags))
    
    ranked.sort(reverse=True)
    
    output = f"AVA NEURAL SEARCH: '{query}'\n"
    count = 0
    for score, topic, tags in ranked[:5]:
        if score < 0.2: continue # Noise suppression
        output += f"• {topic} [Relevance: {int(score*100)}%] — Tags: {tags}\n"
        count += 1
    
    if count == 0: return "No highly relevant matches (Low confidence)."
    
    SEARCH_CACHE.put(query, output)
    return output

# ------------------- Wikipedia & Study Mode -------------------
def fetch_wiki(topic):
    global PENDING_WIKI
    if not INTERNET_ALLOWED:
        return None, None, "Internet disabled."
    
    if CONFIRM_INTERNET:
        print("AVA: Wikipedia needed. Confirm? (y/n)")
        confirm = input("→ ").strip().lower()
        if confirm != 'y':
            return None, None, "Cancelled."
    
    encoded = urllib.parse.quote(topic)
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            extract = data.get('extract', '')
            title = data.get('title', topic)
            if extract:
                PENDING_WIKI['data'] = {'subject': topic, 'extract': extract, 'title': title}
                return extract, title, None
    except:
        return None, None, "Connection failed."
    
    return None, None, "No page found."

def study_mode(subject, conn):
    subject = subject.lower().strip()
    c = conn.cursor()
    # Level 6: Rule Enforcement
    c.execute("SELECT prerequisite FROM rules WHERE topic = ?", (subject,))
    unmet = []
    for (prereq,) in c.fetchall():
        c.execute("SELECT id FROM notes WHERE topic = ? AND access_count > 0", (prereq,))
        if not c.fetchone():
            unmet.append(prereq)
    
    warning = ""
    if unmet:
        warning = f"⚠️ LOGICAL WARNING: Prerequisites not yet studied: {', '.join(unmet)}\n"

    # Prioritize exact topic match
    c.execute("SELECT id, topic, content, tags, access_count FROM notes WHERE topic = ?", (subject,))
    note = c.fetchone()
    
    if not note:
        # Fallback to LIKE
        c.execute("SELECT id, topic, content, tags, access_count FROM notes WHERE topic LIKE ? OR tags LIKE ? LIMIT 1", 
                  (f'%{subject}%', f'%{subject}%'))
        note = c.fetchone()
    
    if not note:
        return f"No local knowledge about '{subject}'.", None
    
    note_id, topic, content, tags, access_count = note
    
    # Update behavioral tracking
    c.execute("UPDATE notes SET access_count = ?, last_accessed = CURRENT_TIMESTAMP, importance = importance + 0.1 WHERE id = ?",
              (access_count + 1, note_id))
    c.execute("INSERT INTO study_logs (note_id) VALUES (?)", (note_id,))
    conn.commit()

    summary = summarize_text(content, level='sections')
    formulas = extract_math(content)
    defs = extract_definitions(content)
    
    # Level 3: Similarity Match
    similar = get_similar_notes(topic, conn)
    
    # Related concepts (Level 2 Links)
    c.execute("SELECT topic FROM notes JOIN links ON notes.id = links.target_id WHERE source_id = ?", (note_id,))
    related = [r[0] for r in c.fetchall()]
    
    # Level 4: Prediction
    predicted = predict_next_topic(note_id, conn)
    
    output = ""
    if warning: output += warning + "\n"
    output += f"=== LEVEL 4 NEURAL STUDY: {topic.upper()} ===\n"
    output += f"Importance: {int(c.execute('SELECT importance FROM notes WHERE id=?', (note_id,)).fetchone()[0]*100)}% | Sessions: {access_count+1}\n"
    output += f"Tags: {tags}\n\n"
    output += f"{summary}\n\n"
    
    if formulas: output += "FORMULAS:\n" + "\n".join(f"• {f}" for f in formulas) + "\n\n"
    if defs: output += "DEFINITIONS:\n" + "\n".join(f"• {d}" for d in defs) + "\n\n"
    
    # Dependency Awareness (Prerequisites: incoming links or related concepts)
    c.execute("SELECT topic FROM notes JOIN links ON notes.id = links.source_id WHERE target_id = ?", (note_id,))
    prereqs = [r[0] for r in c.fetchall()]
    
    # Level 8: Explainability & Evaluation
    score = len(set(summary.split()) & set(content.split())) / max(len(set(summary.split())), 1)
    output += f"\nCONFIDENCE: {int(score*100)}% (Summary overlap score)\n"
    
    sim_text = ", ".join(t for _, t in similar)
    if sim_text: output += f"CONCEPTUALLY RELATED: {sim_text}\n"
    if prereqs: output += f"PREREQUISITES / DEPENDENCIES: {', '.join(prereqs[:5])}\n"
    if related: output += f"TAG LINKS: {', '.join(related[:5])}\n"
    if predicted: output += f"\nNEURAL PREDICTION (Suggested Follow-up): {predicted}\n"
    
    # Explainability
    output += f"SOURCE: {note[3]} | REASON: Direct match for '{subject}' + Priority boost.\n"
    
    return output, note_id

def pin_topic(topic, conn, pin=True):
    c = conn.cursor()
    c.execute("UPDATE notes SET is_pinned = ? WHERE topic = ?", (1 if pin else 0, topic))
    conn.commit()
    status = "pinned (safe from decay)" if pin else "unpinned"
    return f"Topic '{topic}' {status}."

def get_progress(conn):
    c = conn.cursor()
    # Most studied
    c.execute("SELECT topic, access_count FROM notes WHERE access_count > 0 ORDER BY access_count DESC LIMIT 5")
    most_studied = c.fetchall()
    
    # Weak areas (low access + low importance/decayed)
    c.execute("SELECT topic, importance FROM notes WHERE is_pinned = 0 ORDER BY importance ASC LIMIT 3")
    weak = c.fetchall()
    
    # Session counts (Effort tracking)
    c.execute("SELECT COUNT(*) FROM study_logs")
    total_sessions = c.fetchone()[0]
    
    # Basic clustering: Topics by primary tag
    c.execute("SELECT tags, GROUP_CONCAT(topic, ', ') FROM notes GROUP BY tags LIMIT 5")
    clusters = c.fetchall()
    
    output = "=== AVA LEARNING PROGRESS ===\n"
    output += f"Total Effort: {total_sessions} study sessions.\n"
    
    if most_studied:
        output += "\nMOST STUDIED TOPICS (Focus areas):\n" + "\n".join(f"• {t} ({a} sessions)" for t, a in most_studied)
    
    if clusters:
        output += "\nKNOWLEDGE CLUSTERS (By tags):\n" + "\n".join(f"• {tags[:30]}... : {topics[:50]}..." for tags, topics in clusters if tags)
        
    if weak:
        output += "\nPOTENTIAL WEAK AREAS (Memory Decaying):\n" + "\n".join(f"• {t} (Importance: {int(i*100)}%)" for t, i in weak)
    
    c.execute("SELECT COUNT(*) FROM notes")
    total = c.fetchone()[0]
    output += f"\n\nTotal Knowledge Base: {total} topics."
    return output

def rollback(topic, conn):
    c = conn.cursor()
    c.execute("SELECT id FROM notes WHERE topic = ?", (topic,))
    res = c.fetchone()
    if not res: return "Topic not found."
    
    note_id = res[0]
    c.execute("SELECT content, timestamp FROM versions WHERE note_id = ? ORDER BY timestamp DESC LIMIT 1", (note_id,))
    v = c.fetchone()
    if not v: return "No previous versions found."
    
    old_content, ts = v
    # Save current as a version first so we can rollback the rollback
    c.execute("SELECT content FROM notes WHERE id = ?", (note_id,))
    current = c.fetchone()[0]
    c.execute("INSERT INTO versions (note_id, content) VALUES (?, ?)", (note_id, current))
    
    c.execute("UPDATE notes SET content = ? WHERE id = ?", (old_content, note_id))
    # We keep the old version in history but mark the new update
    conn.commit()
    return f"Rolled back '{topic}' to version from {ts}. (Current version saved to history)."

def add_rule(topic, prereq, conn):
    topic = topic.lower().strip()
    prereq = prereq.lower().strip()
    c = conn.cursor()
    c.execute("INSERT INTO rules (topic, prerequisite, constraint_type) VALUES (?, ?, 'PREREQUISITE')", (topic, prereq))
    
    # Add to link graph
    c.execute("SELECT id FROM notes WHERE topic = ?", (topic,))
    t_res = c.fetchone()
    c.execute("SELECT id FROM notes WHERE topic = ?", (prereq,))
    p_res = c.fetchone()
    
    if t_res and p_res:
        # We use relation_type for Level 6+ logical links
        c.execute("INSERT INTO links (source_id, target_id, link_type, relation_type) VALUES (?, ?, 'logic', 'DEPENDENCY')", 
                  (p_res[0], t_res[0]))
        conn.commit()
    return f"Rule set: To master '{topic}', you should first study '{prereq}'."

def get_dependency_graph(topic, conn, depth=0, visited=None):
    topic = topic.lower().strip()
    if visited is None: visited = set()
    if depth > 5 or topic in visited: return ""
    visited.add(topic)
    
    c = conn.cursor()
    # Find all topics that THIS topic depends on
    c.execute("""SELECT n2.topic FROM notes n1 
                 JOIN links l ON n1.id = l.target_id 
                 JOIN notes n2 ON l.source_id = n2.id 
                 WHERE n1.topic = ? AND l.relation_type = 'DEPENDENCY'""", (topic,))
    deps = [row[0] for row in c.fetchall()]
    
    output = "  " * depth + f"└─ {topic}\n"
    for d in deps:
        output += get_dependency_graph(d, conn, depth + 1, visited)
    return output

def compare_topics(t1, t2, conn):
    t1 = t1.lower().strip()
    t2 = t2.lower().strip()
    c = conn.cursor()
    c.execute("SELECT content, tags FROM notes WHERE topic = ?", (t1,))
    r1 = c.fetchone()
    c.execute("SELECT content, tags FROM notes WHERE topic = ?", (t2,))
    r2 = c.fetchone()
    
    if not r1 or not r2: return "One or both topics not found for comparison."
    
    tags1 = set(r1[1].split(", "))
    tags2 = set(r2[1].split(", "))
    common = tags1.intersection(tags2)
    diff1 = tags1 - tags2
    diff2 = tags2 - tags1
    
    # Simple pros/cons or feature check based on keywords
    words1 = set(re.findall(r'\b\w{5,}\b', r1[0].lower()))
    words2 = set(re.findall(r'\b\w{5,}\b', r2[0].lower()))
    overlap = words1.intersection(words2)
    
    output = f"COMPARATIVE ANALYSIS: {t1} vs {t2}\n"
    output += "="*40 + "\n"
    output += f"Shared Concepts: {', '.join(list(common)[:5])}\n"
    output += f"Unique to {t1}: {', '.join(list(diff1)[:5])}\n"
    output += f"Unique to {t2}: {', '.join(list(diff2)[:5])}\n"
    output += f"Content Overlap: {len(overlap)} shared key terms.\n"
    
    # Build a small table
    output += "\n| Feature | " + f"{t1:^15} | {t2:^15} |\n"
    output += "| :--- | :---: | :---: |\n"
    for word in list(overlap)[:3]:
        output += f"| {word.capitalize():10} | ✓ | ✓ |\n"
    for word in list(words1 - words2)[:3]:
        output += f"| {word.capitalize():10} | ✓ | - |\n"
    for word in list(words2 - words1)[:3]:
        output += f"| {word.capitalize():10} | - | ✓ |\n"
    
    return output

def diff_versions(topic, conn):
    import difflib
    c = conn.cursor()
    c.execute("SELECT id, content FROM notes WHERE topic = ?", (topic,))
    res = c.fetchone()
    if not res: return "Topic not found."
    
    note_id, current = res
    c.execute("SELECT content, timestamp FROM versions WHERE note_id = ? ORDER BY timestamp DESC LIMIT 1", (note_id,))
    v = c.fetchone()
    if not v: return "No previous versions to compare."
    
    old, ts = v
    diff = difflib.ndiff(old.splitlines(), current.splitlines())
    res_diff = [line for line in diff if line.startswith('+ ') or line.startswith('- ')]
    
    if not res_diff: return f"No visible changes compared to version from {ts}."
    
    return f"CHANGES FOR '{topic}' (Compared to {ts}):\n" + "\n".join(res_diff)

def timeline(conn):
    c = conn.cursor()
    c.execute("SELECT topic, learned_at FROM notes ORDER BY learned_at DESC LIMIT 10")
    recent = c.fetchall()
    if not recent: return "Timeline empty."
    return "LEARNING TIMELINE:\n" + "\n".join(f"• {t}: {d}" for t, d in recent)

def learn_this(conn):
    global PENDING_WIKI
    if not PENDING_WIKI['data']:
        return "Nothing to learn — use 'study X' first."
    
    data = PENDING_WIKI['data']
    tags = detect_topics(data['extract'])
    c = conn.cursor()
    c.execute("INSERT INTO notes (topic, content, source, tags, is_researched) VALUES (?, ?, ?, ?, 1)",
              (data['title'], data['extract'], "Wikipedia", tags))
    c.execute("INSERT INTO notes_fts (topic, content, source, tags) VALUES (?, ?, ?, ?)",
              (data['title'], data['extract'], "Wikipedia", tags))
    conn.commit()
    PENDING_WIKI['data'] = None
    return f"Saved '{data['title']}' from Wikipedia locally."

# ------------------- Personal Memory -------------------
def remember(conn, text):
    match = re.search(r'remember\s*(my|that)?\s*(.+?)\s+is\s+(.+)', text, re.IGNORECASE)
    if match:
        key = match.group(2).strip()
        value = match.group(3).strip()
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO facts (key, value, importance) VALUES (?, ?, ?)", (key, value, 1.0))
        conn.commit()
        return f"Remembered: {key} → {value}"
    return "Try: remember my name is Alex"

def recall(conn, text):
    query = re.sub(r'(what is my|recall)\s*', '', text.lower()).strip()
    c = conn.cursor()
    c.execute("SELECT key, value, importance, access_count FROM facts WHERE key LIKE ?", (f'%{query}%',))
    results = c.fetchall()
    if results:
        for k, v, imp, acc in results:
            c.execute("UPDATE facts SET access_count = ?, importance = ?, last_accessed = CURRENT_TIMESTAMP WHERE key = ?", 
                      (acc + 1, imp + 0.1, k))
        conn.commit()
        return "I remember:\n" + "\n".join(f"• {r[0]}: {r[1]}" for r in results)
    return f"Nothing about '{query}' yet."

def list_all(conn):
    c = conn.cursor()
    c.execute(f"SELECT key, value FROM facts ORDER BY {TIME_COLUMN} DESC")
    results = c.fetchall()
    if results:
        return "All remembered facts:\n" + "\n".join(f"• {k}: {v}" for k, v in results)
    return "No facts stored yet."

# ------------------- Level 7: Autonomy & Optimization -------------------
def add_reminder(msg, due_at, conn):
    c = conn.cursor()
    c.execute("INSERT INTO reminders (message, due_at) VALUES (?, ?)", (msg, due_at))
    conn.commit()
    return f"Reminder set: '{msg}' for {due_at}"

def check_reminders(conn):
    c = conn.cursor()
    c.execute("SELECT id, message FROM reminders WHERE status = 'PENDING' AND due_at <= CURRENT_TIMESTAMP")
    pending = c.fetchall()
    if pending:
        print("\nAVA: 🔔 ACTIVE REMINDERS:")
        for rid, msg in pending:
            print(f" • {msg}")
            c.execute("UPDATE reminders SET status = 'DONE' WHERE id = ?", (rid,))
        conn.commit()
        print()

def generate_study_plan(conn):
    c = conn.cursor()
    # Logic: High Importance (>0.7), Low Access (<2), Not Pinned
    c.execute("""SELECT topic, importance, access_count FROM notes 
                 WHERE is_cold = 0 AND is_pinned = 0 
                 ORDER BY (importance * 2 - access_count) DESC LIMIT 3""")
    plan = c.fetchall()
    if not plan: return "No study plan needed. You're up to date!"
    
    output = "AVA ADAPTIVE STUDY PLAN:\n"
    for t, imp, acc in plan:
        output += f" • {t} (Importance: {int(imp*100)}% | Sessions: {acc})\n"
    return output

def optimize_resources(conn):
    c = conn.cursor()
    # Memory Pruning: Move very low importance notes to 'cold storage' status
    c.execute("UPDATE notes SET is_cold = 1 WHERE importance < 0.2 AND is_pinned = 0")
    pruned = c.rowcount
    conn.commit()
    if pruned: print(f"AVA: Optimized storage by archiving {pruned} low-relevance topics.")

# ------------------- Level 8: Advanced AI & Evolution -------------------
def evaluate_knowledge(conn):
    c = conn.cursor()
    # Find 'Islands' (notes with no incoming/outgoing dependency links)
    c.execute("""SELECT topic FROM notes WHERE id NOT IN (SELECT source_id FROM links) 
                 AND id NOT IN (SELECT target_id FROM links WHERE relation_type = 'DEPENDENCY')""")
    islands = [r[0] for r in c.fetchall()]
    
    # Average Importance
    c.execute("SELECT AVG(importance) FROM notes")
    avg_imp = c.fetchone()[0] or 0
    
    output = f"AVA SELF-EVALUATION:\n"
    output += f" • Global Knowledge Density: {int(avg_imp*100)}%\n"
    if islands:
        output += f" • Knowledge Islands Found: {', '.join(islands[:5])} (Need better integration)\n"
    return output

def evolution_manager(command):
    # Skill Evolution Placeholder for modular upgrades
    if command == "backup brain":
        import pickle
        with open('ava_brain.weights', 'wb') as f:
            pickle.dump(N_INTENT.weights, f)
        return "Brain weights backed up to 'ava_brain.weights'."
    return "Evolution command not recognized."

# ------------------- Main Loop -------------------
def main():
    conn = init_db()
    
    print("\nWelcome to AVA — Your Private Intelligent Assistant\n")
    
    # Run Level 7 Maintenance
    check_reminders(conn)
    optimize_resources(conn)
    
    # Study session tracking
    current_note_id = None
    study_start_time = None

    while True:
        try:
            cmd = input("You: ").strip()
            if not cmd:
                continue
                
            low = cmd.lower()
            
            if low in ["exit", "quit", "bye"]:
                print("AVA: Goodbye! All your knowledge is safe.")
                break
            
            elif "remember" in low:
                print(f"AVA: {remember(conn, cmd)}\n")
            
            elif any(p in low for p in ["what is my", "recall"]):
                print(f"AVA: {recall(conn, cmd)}\n")
            
            elif "list all" in low:
                print(f"AVA: {list_all(conn)}\n")
            
            elif low.startswith("learn "):
                path_str = cmd[6:].strip()
                if path_str.startswith("http") and ("youtube.com" in path_str or "youtu.be" in path_str):
                    print(f"AVA: Fetching YouTube transcript for {path_str}...")
                    content, timestamps = fetch_youtube_transcript(path_str)
                    if not content:
                        print(f"AVA: Error — {timestamps}\n")
                        continue
                    
                    topic = "youtube_" + path_str.split("v=")[-1][:8]
                    source = path_str
                    tags = "video, youtube, transcript"
                    
                    # Manual learn-path-like injection for YouTube
                    c = conn.cursor()
                    c.execute("SELECT id, content FROM notes WHERE topic = ?", (topic,))
                    existing = c.fetchone()
                    
                    if timestamps: content += "\n\n[TIMESTAMPS]\n" + "\n".join(f"{ts}: {txt[:50]}..." for ts, txt in timestamps[:10])
                    
                    if existing:
                        note_id, old_content = existing
                        if content.strip() != old_content.strip():
                            c.execute("INSERT INTO versions (note_id, content) VALUES (?, ?)", (note_id, old_content))
                            c.execute("UPDATE notes SET content = ?, source = ?, tags = ?, learned_at = CURRENT_TIMESTAMP WHERE id = ?",
                                      (content, source, tags, note_id))
                    else:
                        c.execute("INSERT INTO notes (topic, content, source, tags) VALUES (?, ?, ?, ?)",
                                  (topic, content, source, tags))
                    
                    c.execute("DELETE FROM notes_fts WHERE topic = ?", (topic,))
                    c.execute("INSERT INTO notes_fts (topic, content, source, tags) VALUES (?, ?, ?, ?)",
                              (topic, content, source, tags))
                    
                    conn.commit()
                    print(f"AVA: Successfully learned from YouTube video: '{topic}'.\n")
                else:
                    result = learn_path(path_str, conn)
                    print(f"AVA: {result}\n")
            
            elif low.startswith("study "):
                import time
                # Finish previous session if any
                if current_note_id and study_start_time:
                    duration = int(time.time() - study_start_time)
                    c = conn.cursor()
                    c.execute("INSERT INTO study_logs (note_id, duration) VALUES (?, ?)", (current_note_id, duration))
                    conn.commit()
                
                result, nid = study_mode(cmd[6:].strip(), conn)
                current_note_id = nid
                study_start_time = time.time()
                print(f"AVA:\n{result}\n")
            
            elif low == "learn this": # This block handles the original 'learn this' for PENDING_WIKI
                print(f"AVA: {learn_this(conn)}\n")
            
            elif low.startswith("rollback "):
                print(f"AVA: {rollback(cmd[9:].strip(), conn)}\n")
            
            elif "timeline" in low:
                print(f"AVA: {timeline(conn)}\n")

            elif low.startswith("pin "):
                print(f"AVA: {pin_topic(cmd[4:].strip(), conn, True)}\n")
            
            elif low.startswith("unpin "):
                print(f"AVA: {pin_topic(cmd[6:].strip(), conn, False)}\n")
            
            elif "progress" in low or "stats" in low:
                print(f"AVA: {get_progress(conn)}\n")

            elif low.startswith("similar to "):
                sim = get_similar_notes(cmd[11:].strip(), conn)
                res = ", ".join(f"{t} ({int(s*100)}%)" for s, t in sim)
                print(f"AVA: Similar topics: {res or 'None found.'}\n")

            elif low.startswith("merge ") and " into " in low:
                match = re.search(r"merge (.*) into (.*)", low)
                if match:
                    t2, t1 = match.groups()
                    print(f"AVA: {merge_topics(t1.strip(), t2.strip(), conn)}\n")

            elif low.startswith("require ") and " for " in low:
                match = re.search(r"require (.*) for (.*)", low)
                if match:
                    p, t = match.groups()
                    print(f"AVA: {add_rule(t.strip(), p.strip(), conn)}\n")

            elif low.startswith("graph "):
                print(f"AVA: DEPENDENCY GRAPH\n{get_dependency_graph(cmd[6:].strip(), conn)}\n")

            elif low.startswith("compare ") and " and " in low:
                match = re.search(r"compare (.*) and (.*)", low)
                if match:
                    t1, t2 = match.groups()
                    print(f"AVA:\n{compare_topics(t1.strip(), t2.strip(), conn)}\n")

            elif low.startswith("remind me to ") and " at " in low:
                match = re.search(r"remind me to (.*) at (.*)", low)
                if match:
                    msg, due = match.groups()
                    print(f"AVA: {add_reminder(msg.strip(), due.strip(), conn)}\n")

            elif low in ["plan", "schedule", "planner"]:
                print(f"AVA: {generate_study_plan(conn)}\n")

            elif low in ["evaluate", "audit", "gaps"]:
                print(f"AVA: {evaluate_knowledge(conn)}\n")

            elif low.startswith("evolution "):
                print(f"AVA: {evolution_manager(cmd[10:].strip())}\n")

            elif low.startswith("search "):
                output = search_notes(cmd[7:].strip(), conn)
                print(f"AVA: {output}\n")
                if VOICE_MODE: V_MANAGER.speak(output)

            elif low.startswith("voice "):
                if not VOICE_READY:
                    print("AVA: Voice dependencies missing. Run: pip install vosk pyaudio pyttsx3\n")
                    continue
                if 'on' in low:
                    VOICE_MODE = True
                    print("AVA: Voice mode enabled.\n")
                    V_MANAGER.speak("Voice mode enabled.")
                else:
                    VOICE_MODE = False
                    print("AVA: Voice mode disabled.\n")

            elif low == "listen":
                if not VOICE_READY:
                    print("AVA: Voice dependencies missing.\n")
                    continue
                voice_input = V_MANAGER.listen()
                if voice_input:
                    # Inject voice input into the next iteration by setting cmd
                    # But the loop restarts, so we need to handle it.
                    # Simple fix: Recursively or just re-run logic.
                    # Best: Set cmd and continue to top of while.
                    cmd = voice_input
                    low = cmd.lower()
                    # We continue after this if/elif block
                else:
                    continue

            elif low.startswith("diff "):
                print(f"AVA: {diff_versions(cmd[5:].strip(), conn)}\n")

            else:
                # Level 4: Intent Classification Fallback
                intent, conf = N_INTENT.classify(low, INTENT_VOCAB) or (None, 0)
                if intent and conf > 0.4:
                    print(f"AVA: I'm not quite sure about that command, but it looks like a {intent} request.")
                    if intent == 'STUDY': print("Tip: Use 'study [topic]' to review your knowledge.")
                    elif intent == 'MEMORY': print("Tip: Use 'remember [fact] is [value]' or 'what is my [fact]'.")
                    elif intent == 'SEARCH': print("Tip: Use 'search [query]' or 'similar to [topic]'.")
                    elif intent == 'HISTORY': print("Tip: Use 'timeline' or 'diff [topic]'.")
                    print()
                else:
                    print("AVA: Known commands:\n"
                          "• remember my [fact] is [value]\n"
                          "• what is my [fact]\n"
                          "• search [query]\n"
                          "• study [topic]\n"
                          "• similar to [topic]\n"
                          "• pin/unpin [topic]\n"
                          "• progress / stats\n"
                          "• diff [topic] / rollback [topic] / timeline\n"
                          "• list all / exit\n"
                          "• voice on/off / listen\n")
        
        except KeyboardInterrupt:
            if current_note_id and study_start_time:
                import time # Ensure time is imported for duration calculation
                c = conn.cursor() # Ensure cursor is available
                duration = int(time.time() - study_start_time)
                c.execute("INSERT INTO study_logs (note_id, duration) VALUES (?, ?)", (current_note_id, duration))
                conn.commit()
            print("\nAVA: Goodbye!")
            if conn: conn.close()
            break
        except Exception as e:
            print(f"AVA: Error: {e}\n")
    
    conn.close()

if __name__ == "__main__":
    main()