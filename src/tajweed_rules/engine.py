import re

class TajweedEngine:
    def __init__(self):
        # تصنيف الحروف حسب أحكام "المختصر المفيد"
        self.letters = {
            'izhar': ['أ', 'هـ', 'ع', 'ح', 'غ', 'خ', 'ه'],
            'idgham_ghunnah': ['ي', 'ن', 'م', 'و'],
            'idgham_no_ghunnah': ['ل', 'ر'],
            'iqlab': ['ب'],
            'madd': ['ا', 'و', 'ي'],
            'qalqalah': ['ق', 'ط', 'ب', 'ج', 'د']
        }

    def analyze_text(self, text):
        findings = []
        # تنظيف النص وتقسيمه لكلمات مع الحفاظ على التشكيل
        words = text.split()
        
        for i in range(len(words)):
            word = words[i]
            next_word = words[i+1] if i+1 < len(words) else ""
            
            # --- 1. البحث عن أحكام النون الساكنة والتنوين ---
            # التنوين (ً ٌ ٍ) أو النون الساكنة في آخر الكلمة
            if re.search(r'[ًٌٍ]', word) or word.endswith('ن'):
                if next_word:
                    first_letter = next_word[0]
                    rule, char = self._identify_noon_rule(first_letter)
                    findings.append({
                        "text": f"{word} {next_word}",
                        "rule": rule,
                        "char": char
                    })

            # --- 2. البحث عن الميم والنون المشددتين (حروف الغنة) ---
            if 'ّ' in word:
                if 'ن' in word or 'م' in word:
                    findings.append({
                        "text": word,
                        "rule": "حرف غنة مشدد (حركتان)",
                        "char": "ن/م مشددة"
                    })

            # --- 3. البحث عن القلقلة (إذا كان الحرف ساكناً) ---
            for char in self.letters['qalqalah']:
                if f"{char}ْ" in word: # حرف من قطب جد فوقه سكون
                    findings.append({
                        "text": word,
                        "rule": "قلقلة صغرى",
                        "char": char
                    })

        return findings

    def _identify_noon_rule(self, letter):
        if letter in self.letters['izhar']:
            return "إظهار حلقي", letter
        if letter in self.letters['idgham_ghunnah']:
            return "إدغام بغنة", letter
        if letter in self.letters['idgham_no_ghunnah']:
            return "إدغام بغير غنة", letter
        if letter in self.letters['iqlab']:
            return "إقلاب", letter
        return "إخفاء حقيقي", letter