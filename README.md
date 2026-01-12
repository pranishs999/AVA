# AVA: Autonomous Virtual Assistant (Level 1-9)

AVA is a private, zero-dependency, and highly intelligent personal AI assistant built entirely in Python. It evolves through a 9-level roadmap, starting from basic file management to advanced neuro-symbolic reasoning and offline voice intelligence.

## ✨ Key Features

- **🧠 Neuro-Symbolic Intelligence**: Combines a native neural intent classifier with rule-based logic and a knowledge graph.
- **🎙️ Offline Voice Interface**: Voice-activated commands (STT) and speech synthesis (TTS) using Vosk and pyttsx3.
- **📚 Multi-Modal Learning**: Ingests Text, PDF, Code (Python), Video Transcripts (SRT/VTT), and YouTube videos.
- **🖼️ Pseudo-OCR**: Extracts text from SVGs and binary image metadata without external dependencies.
- **🛡️ Privacy First**: 100% local execution. No cloud APIs, no data telemetry.
- **⚡ Advanced Optimization**: 16-bit weight quantization and LRU caching for high performance on minimal hardware.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- (Optional for Voice) `pip install vosk pyaudio pyttsx3`

### Installation
1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd AVA
   ```
2. (Optional) Download a Vosk model to the `model/` folder for voice support.

### Running AVA
```bash
python ava_v1.py
```

## 🛠️ Roadmap Status

| Level | Feature | Status |
| :--- | :--- | :--- |
| 1-4 | Core Neural Intelligence | ✅ Complete |
| 5 | Multi-Modal (Code/Video/OCR) | ✅ Complete |
| 6 | Reasoning & Rule Engine | ✅ Complete |
| 7 | Autonomy & Optimization | ✅ Complete |
| 8 | Self-Evaluation & Evolution | ✅ Complete |
| 9 | Voice Interaction | ✅ Complete |

## ⚖️ License
MIT License.
