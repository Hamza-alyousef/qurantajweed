import sys
from pathlib import Path

# إضافة المسارات
sys.path.append(str(Path(__file__).parent.parent))
from src.tajweed_rules.engine import TajweedEngine

def main():
    engine = TajweedEngine()
    
    # تأكد من وجود نص مشكل (بالحركات) في هذا الملف
    ref_file = Path("data/reference/page70_reference.txt")
    
    if not ref_file.exists():
        print("❌ ملف المرجع غير موجود.")
        return

    with open(ref_file, "r", encoding="utf-8") as f:
        text = f.read()

    results = engine.analyze_text(text)

    print("\n" + "="*85)
    print(f"{'المقطع القرآني':<35} | {'الحرف المعني':<15} | {'الحكم المستخرج'}")
    print("="*85)

    for item in results:
        # عرض أول كلمتين من المقطع ليكون الجدول منظماً
        display_text = " ".join(item['text'].split()[:2])
        print(f"{display_text:<35} | {item['char']:<15} | {item['rule']}")

    print("="*85)
    print(f"إجمالي الأحكام المكتشفة: {len(results)}")

if __name__ == "__main__":
    main()