# src/utils/reference_comparator.py
import re
from pathlib import Path

def load_reference_text(page_num):
    """تحميل النص المرجعي للصفحة المطلوبة"""
    ref_path = Path(f"data/reference/page{page_num}_reference.txt")
    if not ref_path.exists():
        raise FileNotFoundError(f"الملف المرجعي غير موجود: {ref_path}")
    
    with open(ref_path, 'r', encoding='utf-8') as f:
        text = f.read().strip()
    return text

def normalize_text(text):
    """توحيد النص لمقارنة أفضل (إزالة الحركات والمسافات الزائدة)"""
    # إزالة الحركات (الفتحة، الضمة، الكسرة، السكون، الشدة، التنوين)
    text = re.sub(r'[ًٌٍَُِّْ]', '', text)
    # إزالة علامات التطويل (ٰ)
    text = re.sub(r'[ٰ]', '', text)
    # توحيد الألف المقصورة
    text = text.replace('ى', 'ي')
    # إزالة المسافات الزائدة
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def compare_texts(transcribed, reference):
    """مقارنة النص المُفرَّغ مع المرجع وإرجاع قائمة بالأخطاء"""
    transcribed_norm = normalize_text(transcribed)
    ref_norm = normalize_text(reference)
    
    # تقسيم النص إلى كلمات
    transcribed_words = transcribed_norm.split()
    ref_words = ref_norm.split()
    
    errors = []
    min_len = min(len(transcribed_words), len(ref_words))
    
    for i in range(min_len):
        if transcribed_words[i] != ref_words[i]:
            errors.append({
                'position': i,
                'expected': ref_words[i],
                'found': transcribed_words[i]
            })
    
    # إذا كان النص المفرغ أطول أو أقصر
    if len(transcribed_words) > len(ref_words):
        for i in range(len(ref_words), len(transcribed_words)):
            errors.append({
                'position': i,
                'expected': 'لا كلمة',
                'found': transcribed_words[i]
            })
    elif len(ref_words) > len(transcribed_words):
        for i in range(len(transcribed_words), len(ref_words)):
            errors.append({
                'position': i,
                'expected': ref_words[i],
                'found': 'كلمة ناقصة'
            })
    
    return errors
def clean_repetitions(text):
    """إزالة الكلمات المتكررة والمقاطع المكررة من النص"""
    words = text.split()
    if not words:
        return text
    
    cleaned = []
    last_word = ""
    repeat_count = 1
    
    for word in words:
        if word == last_word:
            repeat_count += 1
            if repeat_count <= 2:  # نسمح بتكرار واحد فقط
                cleaned.append(word)
        else:
            cleaned.append(word)
            last_word = word
            repeat_count = 1
    
    # إزالة التكرارات الأطول (مثل تكرار جمل كاملة)
    result = " ".join(cleaned)
    
    # نمط للبحث عن تكرار الجمل (3 كلمات متكررة أو أكثر)
    import re
    # نبحث عن تكرار لنفس النمط (على الأقل 3 كلمات متكررة مرتين)
    pattern = r'\b(\w+(?:\s+\w+){2,})(?:\s+\1)+\b'
    result = re.sub(pattern, r'\1', result)
    
    return result

def normalize_text_for_comparison(text):
    """تطبيع النص للمقارنة (إزالة الحركات والرموز)"""
    import re
    # إزالة علامات التشكيل والوقف
    text = re.sub(r'[ًٌٍَُِّْۖۗۙۚۛۜ]', '', text)
    # إزالة علامات التطويل والألف المقصورة
    text = text.replace('ٰ', '').replace('ى', 'ي')
    # توحيد التاء المربوطة
    text = text.replace('ة', 'ه')
    # إزالة المسافات الزائدة
    text = re.sub(r'\s+', ' ', text).strip()
    return text
def print_corrections(errors):
    """عرض الأخطاء بشكل جميل للمستخدم"""
    if not errors:
        print("✅ التلاوة صحيحة تماماً!")
        return
    
    print(f"⚠️ وجدت {len(errors)} خطأ:")
    for err in errors[:20]:  # حد أقصى 20 خطأ للعرض
        print(f"   الكلمة رقم {err['position']+1}: توقع '{err['expected']}' لكن وجد '{err['found']}'")