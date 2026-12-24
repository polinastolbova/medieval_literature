import time
import re
from pathlib import Path
from pythonosc import udp_client

SC_IP = "127.0.0.1"
SC_PORT = 57120
client = udp_client.SimpleUDPClient(SC_IP, SC_PORT)

VOWELS = set("aeiouyAEIOUY")

CATALOG = {
    "1": {
        "title": "Augustine — Confessions (Contemplative / Memory)",
        "file": "texts/augustine_confessions.txt",
        "base_freq": 110.0,
        "tempo": 0.35,
    },
    "2": {
        "title": "Dante — Divine Comedy (Dramatic / Threshold)",
        "file": "texts/dante_inferno.txt",
        "base_freq": 98.0,
        "tempo": 0.30,
    },
    "3": {
        "title": "Beowulf (Heroic / Sub-bass & Percussion)",
        "file": "texts/beowulf.txt",
        "base_freq": 73.42,
        "tempo": 0.28,
    },
    "4": {
        "title": "Francois Villon — Ballade (Melancholic / Lyrical)",
        "file": "texts/villon_ballade.txt",
        "base_freq": 146.83,
        "tempo": 0.32,
    },
}


def analyze_sentence(sentence: str):
    words = re.findall(r"\b\w+\b", sentence)
    if not words:
        return None

    letters = [ch for ch in sentence if ch.isalpha()]
    vowel_count = sum(1 for ch in letters if ch in VOWELS)
    vowel_ratio = vowel_count / len(letters) if letters else 0.5
    avg_word_len = sum(len(w) for w in words) / len(words)
    has_bell_trigger = 1 if any(p in sentence for p in ["?", "!", ";", ":"]) else 0

    return {
        "word_count": len(words),
        "avg_word_len": round(avg_word_len, 2),
        "vowel_ratio": round(vowel_ratio, 3),
        "bell_trigger": has_bell_trigger,
    }


def stream_text_to_sc(entry: dict):
    path = Path(entry["file"])
    if not path.exists():
        print(f"[Error] File not found: {path}")
        return

    raw_text = path.read_text(encoding="utf-8")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_text) if s.strip()]

    base_freq = entry["base_freq"]
    client.send_message("/atlas/basefreq", float(base_freq))

    print(f"\n=== {entry['title']} ===")
    print(f"Base Frequency: {base_freq} Hz | Segments: {len(sentences)}\n")

    scale_ratios = [1.0, 1.125, 1.25, 1.5, 1.667, 2.0]

    for idx, sentence in enumerate(sentences, start=1):
        metrics = analyze_sentence(sentence)
        if not metrics:
            continue

        cutoff_freq = 300.0 + (metrics["vowel_ratio"] * 2100.0)
        grain_density = min(18.0, max(2.0, metrics["avg_word_len"] * 1.8))
        room_decay = min(6.0, max(1.5, metrics["avg_word_len"] * 0.6))

        client.send_message("/atlas/filter", float(cutoff_freq))
        client.send_message("/atlas/density", float(grain_density))
        client.send_message("/atlas/decay", float(room_decay))

        if metrics["bell_trigger"] == 1:
            pitch_mult = scale_ratios[idx % len(scale_ratios)]
            client.send_message("/atlas/bell", float(base_freq * 2.0 * pitch_mult))

        print(f'[{idx}/{len(sentences)}] "{sentence[:55]}..."')
        print(
            f"   -> Cutoff: {cutoff_freq:.0f} Hz | Density: {grain_density:.1f} | "
            f"Decay: {room_decay:.1f}s | Bell: {bool(metrics['bell_trigger'])}"
        )

        wait_time = max(1.2, metrics["word_count"] * entry["tempo"])
        time.sleep(wait_time)

    print("\n--- Sonification finished ---")


if __name__ == "__main__":
    print("EchoForma — Medieval Literature Text-to-OSC Sonifier")
    for key, item in CATALOG.items():
        print(f"  [{key}] {item['title']}")

    choice = input("\nSelect a text to sonify (1-4): ").strip()
    if choice in CATALOG:
        stream_text_to_sc(CATALOG[choice])
    else:
        print("Invalid selection. Running default (1)...")
        stream_text_to_sc(CATALOG["1"])
