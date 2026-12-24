Medieval Text-to-OSC Sonifier

A computational bridge developed within the EchoForma research practice, connecting literary text analysis in Python with real-time algorithmic sound synthesis in SuperCollider.
This repository accompanies the virtual sound exhibition An Acoustic Atlas of Medieval Literature.

Architecture & Methodology

Instead of literal vocal narration or pre-recorded samples, this system treats historical texts as structural scores. A Python parser reads literary excerpts sentence-by-sentence, extracting phonetic and rhythmic metrics, and transmits them via OSC (Open Sound Control) to control multi-layered SynthDef processes in SuperCollider:
• Sentence Length (word_count) → Controls temporal pacing and phrase duration.
• Phonetic Vowel Ratio (vowel_ratio) → Modulates resonant low-pass filter cutoff frequencies (timbral brightness).
• Average Word Length (avg_word_len) → Scales granular impulse density and spatial reverb decay.
• Punctuation Cadence (?, !, ;, —) → Triggers modal bell resonances (\sacredBell).

Repository Structure

├── sonifier.py                     # Python text parser & OSC client
├── receiver.scd                    # SuperCollider SynthDefs & OSC responders
├── texts/
│   └── augustine_confessions.txt   # Sample excerpt (Augustine, Book XI)
└── README.md

Quick Start

1. Install Python dependency:bash
pip install python-osc
Use code with caution.
2. Start SuperCollider engine:
Open receiver.scd in SuperCollider, select all (Ctrl+A / Cmd+A), and evaluate (Ctrl+Enter / Cmd+Enter). Verify the console prints: EchoForma OSC Receiver ready on port 57120.
3. Run the Python sonifier:bash
python sonifier.py
Use code with caution.
