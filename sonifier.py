import time
import re
from pathlib import Path
from pythonosc import udp_client

Настройки OSC-подключения к SuperCollider (стандартный порт sclang — 57120)

SC_IP = "127.0.0.1"
SC_PORT = 57120
client = udp_client.SimpleUDPClient(SC_IP, SC_PORT)
VOWELS = set("aeiouyаеёиоуыэюяAEIOUYАЕЁИОУЫЭЮЯ")
def analyze_sentence(sentence: str) -> dict:
"""
Извлекает структурные и фонетические метрики из предложения:
- word_count: количество слов (определяет общую длительность фразы)
- avg_word_len: средняя длина слова (влияет на время реверберации)
- vowel_ratio: доля гласных (управляет частотой среза фильтра — светлотой тембра)
- has_pause_punct: наличие сильной пунктуации (запускает резонансный колокол)
"""
words = re.findall(r"\b\w+\b", sentence)
if not words:
return None
letters = [ch for ch in sentence if ch.isalpha()]
vowel_count = sum(1 for ch in letters if ch in VOWELS)
vowel_ratio = vowel_count / len(letters) if letters else 0.5
avg_word_len = sum(len(w) for w in words) / len(words)

Проверяем, заканчивается ли фраза вопросом, восклицанием или точкой с запятой

has_bell_trigger = 1 if any(p in sentence for p in ["?", "!", ";", "—"]) else 0
return {
"word_count": len(words),
"avg_word_len": round(avg_word_len, 2),
"vowel_ratio": round(vowel_ratio, 3),
"bell_trigger": has_bell_trigger,
}
def stream_text_to_sc(filepath: str, tempo_scale: float = 0.35):
"""Читает текстовый файл по предложениям и транслирует параметры в SuperCollider."""
path = Path(filepath)
if not path.exists():
print(f"[Error] Файл не найден: {filepath}")
return
raw_text = path.read_text(encoding="utf-8")
Разбиваем текст на предложения

sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_text) if s.strip()]
print(f"--- Запуск сонификации: {path.name} ({len(sentences)} фрагментов) ---")
print(f"--- Отправка OSC-сообщений на {SC_IP}:{SC_PORT} ---\n")
for idx, sentence in enumerate(sentences, start=1):
metrics = analyze_sentence(sentence)
if not metrics:
continue

Маппинг текстовых данных в акустические параметры:


1. Частота фильтра (от 300 Гц при обилии согласных до 2400 Гц при обилии гласных)

cutoff_freq = 300.0 + (metrics["vowel_ratio"] * 2100.0)

2. Плотность гранулярных импульсов (от 2 до 18 импульсов/сек)

grain_density = min(18.0, max(2.0, metrics["avg_word_len"] * 1.8))

3. Время затухания пространства (от 1.5 до 6.0 сек)

room_decay = min(6.0, max(1.5, metrics["avg_word_len"] * 0.6))

Отправка OSC-сообщений в SuperCollider

client.send_message("/atlas/filter", float(cutoff_freq))
client.send_message("/atlas/density", float(grain_density))
client.send_message("/atlas/decay", float(room_decay))
if metrics["bell_trigger"] == 1:
# Высота колокола зависит от индекса предложения в модальном строе
scale_ratios = [1.0, 1.125, 1.25, 1.5, 1.667, 2.0]
pitch_mult = scale_ratios[idx % len(scale_ratios)]
client.send_message("/atlas/bell", float(220.0 * pitch_mult))
print(f"[{idx}/{len(sentences)}] "{sentence[:55]}..."")
print(
f"   -> Cutoff: {cutoff_freq:.0f} Hz | Density: {grain_density:.1f} | "
f"Decay: {room_decay:.1f}s | Bell: {bool(metrics['bell_trigger'])}"
)
# Пауза перед следующим предложением пропорциональна количеству слов
wait_time = max(1.2, metrics["word_count"] * tempo_scale)
time.sleep(wait_time)
print("\n--- Сонификация текста завершена ---")
if name == "main":

Пример запуска на отрывке из «Исповеди» Августина

stream_text_to_sc("texts/augustine_confessions.txt", tempo_scale=0.35)
