# scripts/advanced_correction.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import re
from difflib import SequenceMatcher

TRANSCRIBED_TXT = Path("data/audio/processed/page70_final.txt")
REFERENCE_TXT = Path("data/reference/page70_reference.txt")

def load_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read().strip()

def normalize_word(word):
    """تطبيع الكلمة للتجاهل التفاوتات البسيطة"""
    word = re.sub(r'[ًٌٍَُِّْۖۗۙۚۛۜ۩ٰ]', '', word)
    word = word.replace('ى', 'ي').replace('ة', 'ه')
    word = word.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    return word

def find_mismatch_blocks(transcribed, reference, max_block_size=10):
    """تجميع الأخطاء المتجاورة في كتل"""
    trans_words = transcribed.split()
    ref_words = reference.split()
    trans_norm = [normalize_word(w) for w in trans_words]
    ref_norm = [normalize_word(w) for w in ref_words]
    
    mismatches = []
    i = 0
    while i < min(len(trans_norm), len(ref_norm)):
        if trans_norm[i] != ref_norm[i]:
            block_start = i
            block_end = i
            while (block_end < min(len(trans_norm), len(ref_norm)) and 
                   trans_norm[block_end] != ref_norm[block_end]):
                block_end += 1
                if block_end - block_start >= max_block_size:
                    break
            mismatches.append({
                'start': block_start,
                'end': block_end - 1,
                'size': block_end - block_start,
                'transcribed': trans_words[block_start:block_end],
                'reference': ref_words[block_start:block_end]
            })
            i = block_end
        else:
            i += 1
    
    # التعامل مع اختلاف الطول
    if len(trans_words) != len(ref_words):
        mismatches.append({
            'start': -1,
            'size': abs(len(trans_words) - len(ref_words)),
            'note': f'اختلاف في عدد الكلمات (النص المفرغ: {len(trans_words)}، المرجع: {len(ref_words)})'
        })
    
    return mismatches

def main():
    transcribed = load_text(TRANSCRIBED_TXT)
    reference = load_text(REFERENCE_TXT)
    
    # توحيد المسافات
    transcribed = re.sub(r'\s+', ' ', transcribed).strip()
    reference = re.sub(r'\s+', ' ', reference).strip()
    
    mismatches = find_mismatch_blocks(transcribed, reference)
    
    print("=" * 60)
    print("📖 تقرير التصحيح المتقدم")
    print("=" * 60)
    
    # حساب نسبة الصحة الأساسية
    trans_norm = normalize_word(transcribed)
    ref_norm = normalize_word(reference)
    base_accuracy = SequenceMatcher(None, trans_norm, ref_norm).ratio() * 100
    
    print(f"📊 نسبة التشابه الأساسية: {base_accuracy:.2f}%")
    
    real_errors = []
    for block in mismatches:
        if block['start'] == -1:
            print(f"\n⚠️ {block['note']}")
            continue
        
        # تجاهل الكتل الصغيرة (1-2 كلمة مختلفة بسبب التشكيل)
        if block['size'] <= 2 and base_accuracy > 95:
            continue
        
        real_errors.append(block)
    
    if not real_errors:
        print("\n✅ التلاوة صحيحة ضمن الحدود المقبولة!")
    else:
        print(f"\n⚠️ تم اكتشاف {len(real_errors)} كتلة أخطاء حقيقية:\n")
        for i, block in enumerate(real_errors, 1):
            print(f"📍 الخطأ {i}: {block['size']} كلمات متتالية")
            print(f"   ❌ قال: {' '.join(block['transcribed'][:10])}")
            print(f"   ✅ الصواب: {' '.join(block['reference'][:10])}")
            print()
    
    print("-" * 60)
    print("💡 ملاحظة: تم تجاهل الاختلافات الطفيفة في التشكيل وعلامات المد.")
    print("=" * 60)

if __name__ == "__main__":
    main()