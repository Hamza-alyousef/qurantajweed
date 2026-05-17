# scripts/colorize_tajweed.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import json
import re

# ================== المسارات ==================
TAJWEED_JSON = Path("data/reference/tajweed.hafs.uthmani-pause-sajdah.json")
REFERENCE_TXT = Path("data/reference/page70_reference.txt")
# =============================================

# ألوان ANSI للعرض في الطرفية
COLORS = {
    "madd_2": "\033[94m",           # أزرق للمد الطبيعي
    "madd_246": "\033[96m",         # سماوي للمد 2/4/6
    "madd_6": "\033[36m",           # فيروزي للمد 6 حركات
    "madd_muttasil": "\033[92m",    # أخضر للمد المتصل
    "madd_munfasil": "\033[93m",    # أصفر للمد المنفصل
    "ghunnah": "\033[95m",          # وردي للغنة
    "ikhfa": "\033[91m",            # أحمر للإخفاء
    "idghaam_ghunnah": "\033[35m",  # أرجواني للإدغام بغنة
    "iqlab": "\033[33m",            # ذهبي للإقلاب
    "qalqalah": "\033[32m",         # أخضر فاتح للقلقلة
    "default": "\033[0m"            # إعادة تعيين اللون
}

def load_tajweed_rules(surah, ayah):
    """تحميل قواعد التجويد لآية محددة (رقم السورة والآية)"""
    if not TAJWEED_JSON.exists():
        print(f"❌ ملف التجويد غير موجود: {TAJWEED_JSON}")
        return []
    
    with open(TAJWEED_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    for item in data:
        if item['surah'] == surah and item['ayah'] == ayah:
            return item.get('annotations', [])
    return []

def colorize_text(text, annotations):
    """تلوين النص بناءً على قواعد التجويد"""
    if not annotations:
        return text
    
    # تعطيل التلوين إذا كانت الطرفية لا تدعمه
    if not sys.stdout.isatty():
        return text
    
    # ترتيب التعليقات من الأطول إلى الأقصر لتجنب تداخل الألوان
    sorted_ann = sorted(annotations, key=lambda x: x['end'] - x['start'], reverse=True)
    
    result = text
    offset = 0
    
    for ann in sorted_ann:
        rule = ann['rule']
        start, end = ann['start'], ann['end']
        
        color = COLORS.get(rule, COLORS['default'])
        
        # تطبيق اللون مع مراعاة الإزاحة من الإضافات السابقة
        result = (result[:start+offset] + 
                 color + result[start+offset:end+offset] + COLORS['default'] + 
                 result[end+offset:])
        offset += len(color) + len(COLORS['default'])
    
    return result

def display_verse_colored(surah, ayah, verse_text):
    """عرض آية واحدة ملونة"""
    rules = load_tajweed_rules(surah, ayah)
    colored = colorize_text(verse_text, rules)
    print(f"\n📖 {surah}:{ayah}")
    print(colored)
    
    # عرض القواعد الموجودة (اختياري)
    if rules:
        rules_list = [f"{COLORS.get(r['rule'], '')}{r['rule']}{COLORS['default']}" for r in rules[:5]]
        print(f"   🏷️ الأحكام: {', '.join(rules_list)}")

def main():
    """تشغيل مثال توضيحي"""
    print("=" * 60)
    print("🎨 أداة تلوين أحكام التجويد")
    print("=" * 60)
    
    # مثال: الآية 154 من سورة آل عمران
    example_text = "ثُمَّ أَنزَلَ عَلَيْكُم مِّن بَعْدِ الْغَمِّ أَمَنَةً نُّعَاسًا يَغْشَىٰ طَائِفَةً مِّنكُمْ"
    display_verse_colored(3, 154, example_text)
    
    print("\n" + "=" * 60)
    print("💡 مفتاح الألوان:")
    for rule, color in COLORS.items():
        if rule != "default":
            print(f"   {color}{rule}\033[0m")
    print("=" * 60)

if __name__ == "__main__":
    main()