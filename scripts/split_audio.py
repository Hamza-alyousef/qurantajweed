# scripts/split_audio.py
import librosa
import soundfile as sf
from pathlib import Path

def parse_time(t):
    """
    تحويل صيغة الوقت إلى ثوانٍ (float)
    يدعم: "21", "1:07", "3:01.5", "1:07.3"
    """
    t = t.strip().lower()
    if t == "end":
        return None
    if ':' in t:
        parts = t.split(':')
        minutes = int(parts[0])
        # الجزء الثاني قد يكون "07" أو "07.5"
        seconds_part = parts[1]
        if '.' in seconds_part:
            seconds = float(seconds_part)
        else:
            seconds = int(seconds_part)
        return minutes * 60 + seconds
    else:
        # رقم عادي قد يكون صحيحاً أو عشرياً
        return float(t)

# التوقيتات المعدلة - المقطع 13 ينتهي عند 3:01.5
segments_raw = [
    ("0", "21"),          # 1
    ("23", "32"),         # 2
    ("38", "49"),         # 3
    ("50", "59"),         # 4
    ("59", "1:07"),       # 5
    ("1:07", "1:18"),     # 6
    ("1:19", "1:32"),     # 7
    ("1:33", "1:49"),     # 8
    ("1:50", "2:03"),     # 9
    ("2:03", "2:12"),     # 10
    ("2:15", "2:34"),     # 11
    ("2:34", "2:48"),     # 12
    ("2:50", "3:01.5"),   # 13 (ينتهي عند 3:01.5)
    ("3:10", "3:32"),     # 14
    ("3:34", "3:59"),     # 15
    ("4:01", "4:10"),     # 16
    ("4:19", "end"),      # 17
]

def main():
    input_path = Path("data/audio/raw/page_70.wav")
    if not input_path.exists():
        print(f"❌ الملف غير موجود: {input_path}")
        return
    y, sr = librosa.load(input_path, sr=16000)
    total = len(y)/sr
    print(f"🎵 الملف الأصلي: {total:.2f} ثانية")
    out_dir = Path("data/audio/chunks")
    out_dir.mkdir(parents=True, exist_ok=True)

    for i, (start_str, end_str) in enumerate(segments_raw, 1):
        start = parse_time(start_str)
        end = parse_time(end_str) if end_str.lower() != "end" else total
        if start is None or end is None:
            end = total
        if start >= end or start >= total:
            print(f"⚠️ تخطي المقطع {i}: {start} -> {end}")
            continue
        s = int(start*sr)
        e = int(min(end, total)*sr)
        chunk = y[s:e]
        sf.write(out_dir / f"chunk_{i:02d}.wav", chunk, sr)
        print(f"✅ المقطع {i}: {start:.2f}s -> {end:.2f}s (طول {len(chunk)/sr:.2f}s)")

    print(f"\n🎉 تم الحفظ في {out_dir}")

if __name__ == "__main__":
    main()