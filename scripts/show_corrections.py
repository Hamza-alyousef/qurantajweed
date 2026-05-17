# scripts/show_corrections.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import re
from difflib import SequenceMatcher

# المسارات
TRANSCRIBED_TXT = Path("data/audio/processed/page70_final.txt")
REFERENCE_TXT = Path("data/reference/page70_reference.txt")

def load_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read().strip()

def normalize_word(word):
    """تطبيع الكلمة لمقارنة أفضل (إزالة التشكيل وعلامات المد والوقف)"""
    # إزالة علامات التشكيل والمد والوقف
    word = re.sub(r'[ًٌٍَُِّْۖۗۙۚۛۜ۩ٰ]', '', word)
    # توحيد الألف والياء والتاء المربوطة
    word = word.replace('ى', 'ي').replace('ة', 'ه')
    word = word.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    return word

def compare_and_show(transcribed, reference):
    """مقارنة النصين كلمة بكلمة وإظهار الاختلافات"""
    transcribed_words = transcribed.split()
    ref_words = reference.split()
    
    # تطبيع الكلمات للمقارنة
    transcribed_norm = [normalize_word(w) for w in transcribed_words]
    ref_norm = [normalize_word(w) for w in ref_words]
    
    errors = []
    min_len = min(len(transcribed_norm), len(ref_norm))
    
    for i in range(min_len):
        if transcribed_norm[i] != ref_norm[i]:
            errors.append({
                'index': i,
                'original': transcribed_words[i],
                'correct': ref_words[i],
                'context_start': max(0, i-3),
                'context_end': min(len(ref_words), i+4)
            })
    
    return errors, transcribed_words, ref_words

def highlight_error(text, error_word, correct_word):
    """تلوين الخطأ في النص (للواجهة النصية)"""
    return text.replace(error_word, f"\033[91m{error_word}\033[0m (صوابها: {correct_word})")

def main():
    # تحميل النصوص
    transcribed = load_text(TRANSCRIBED_TXT)
    reference = load_text(REFERENCE_TXT)
    
    # توحيد المسافات
    transcribed = re.sub(r'\s+', ' ', transcribed).strip()
    reference = re.sub(r'\s+', ' ', reference).strip()
    
    # المقارنة
    errors, trans_words, ref_words = compare_and_show(transcribed, reference)
    
    print("=" * 60)
    print("🔍 تقرير التصحيح")
    print("=" * 60)
    
    if not errors:
        print("✅ التلاوة صحيحة تماماً!")
    else:
        print(f"⚠️ عدد الأخطاء: {len(errors)}\n")
        
        # عرض الأخطاء بشكل جميل
        for err in errors[:20]:  # أقصى 20 خطأ
            context_start = max(0, err['index'] - 2)
            context_end = min(len(ref_words), err['index'] + 3)
            context = " ".join(ref_words[context_start:context_end])
            
            print(f"📌 الكلمة رقم {err['index']+1}:")
            print(f"   ❌ قال: {err['original']}")
            print(f"   ✅ الصواب: {err['correct']}")
            print(f"   📖 في السياق: ... {context} ...")
            print()
    
    # إحصاءات
    print("-" * 60)
    print(f"📊 إحصاءات:")
    print(f"   - إجمالي الكلمات في المرجع: {len(ref_words)}")
    print(f"   - الكلمات الخاطئة: {len(errors)}")
    print(f"   - نسبة الصحة: {(len(ref_words)-len(errors))/len(ref_words)*100:.2f}%")
    print("=" * 60)

if __name__ == "__main__":
    main()