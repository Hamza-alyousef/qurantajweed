import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import librosa
import torch
import re
from src.models.whisper_loader import load_whisper_model, remove_consecutive_repetitions

CHUNKS_DIR = Path("data/audio/chunks")
REF_TXT = Path("data/reference/page70_reference.txt")
OUT_TXT = Path("data/audio/processed/page70_final.txt")

def load_reference(path):
    if not path.exists():
        return ""
    with open(path, 'r', encoding='utf-8') as f:
        return re.sub(r'\s+', ' ', f.read().strip())

def normalize(text):
    text = re.sub(r'[ًٌٍَُِّْۖۗۙۚۛۜ۩]', '', text)
    text = text.replace('ى','ي').replace('ة','ه')
    text = text.replace('أ','ا').replace('إ','ا').replace('آ','ا')
    return re.sub(r'\s+', ' ', text).strip()

def remove_overlap(merged, new, max_words=30):
    if not merged or not new:
        return new
    mw = merged.split()
    nw = new.split()
    best = 0
    for l in range(min(max_words, len(mw), len(nw)), 2, -1):
        if " ".join(mw[-l:]) == " ".join(nw[:l]):
            best = l
            break
    if best:
        new = " ".join(nw[best:])
        print(f"   🔄 حذف {best} كلمات مشتركة")
    return new

def main():
    if not CHUNKS_DIR.exists():
        print("❌ قم بتشغيل split_audio.py أولاً")
        return
    chunks = sorted(CHUNKS_DIR.glob("chunk_*.wav"))
    if not chunks:
        print("❌ لا توجد مقاطع")
        return
    print(f"🎙️ وجدت {len(chunks)} مقطع")

    processor, model, device = load_whisper_model()
    full = ""
    for i, ch in enumerate(chunks, 1):
        print(f"📁 المقطع {i}: {ch.name}")
        y, sr = librosa.load(ch, sr=16000)
        inp = processor(y, sampling_rate=sr, return_tensors="pt").input_features.to(device)
        with torch.no_grad():
            ids = model.generate(inp)
        text = processor.batch_decode(ids, skip_special_tokens=True)[0]
        text = remove_consecutive_repetitions(text)
        if full:
            text = remove_overlap(full, text)
        if text:
            full = (full + " " + text).strip()
    full = remove_consecutive_repetitions(full)
    OUT_TXT.parent.mkdir(exist_ok=True)
    OUT_TXT.write_text(full, encoding='utf-8')
    print(f"\n💾 النص المحفوظ: {OUT_TXT}")

    ref = load_reference(REF_TXT)
    if ref:
        from difflib import SequenceMatcher
        sim = SequenceMatcher(None, normalize(full), normalize(ref)).ratio()
        print(f"📊 نسبة التشابه مع المرجع: {sim:.2%}")
    else:
        print("⚠️ لا يوجد ملف مرجعي للمقارنة")

if __name__ == "__main__":
    main()