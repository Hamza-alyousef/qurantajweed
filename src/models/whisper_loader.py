import librosa
import numpy as np
import torch
import re
from transformers import WhisperProcessor, WhisperForConditionalGeneration

MODEL_NAME = "basharalrfooh/whisper-small-quran"

_processor = None
_model = None
_device = None

def load_whisper_model():
    global _processor, _model, _device
    if _processor is None:
        print("🚀 جاري تحميل نموذج Whisper Small...")
        _device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"📱 استخدام الجهاز: {_device}")
        
        _processor = WhisperProcessor.from_pretrained(MODEL_NAME)
        _model = WhisperForConditionalGeneration.from_pretrained(MODEL_NAME)
        _model = _model.to(_device)
        _model.config.forced_decoder_ids = _processor.get_decoder_prompt_ids(language="arabic", task="transcribe")
        _model.config.suppress_tokens = []
        print("✅ تم تحميل النموذج بنجاح!")
    return _processor, _model, _device

def remove_consecutive_repetitions(text):
    """إزالة التكرارات المتتالية للكلمات والجمل القصيرة"""
    if not text:
        return text
    words = text.split()
    if len(words) < 2:
        return text
    
    # إزالة تكرار الكلمات المتتالية
    cleaned = []
    i = 0
    while i < len(words):
        cleaned.append(words[i])
        j = i+1
        while j < len(words) and words[j] == words[i]:
            j += 1
        i = j
    text = " ".join(cleaned)
    words = text.split()
    
    # إزالة تكرار الجمل القصيرة (2-8 كلمات)
    changed = True
    for _ in range(5):
        if not changed:
            break
        changed = False
        words = text.split()
        for plen in range(2, min(9, len(words)//2+1)):
            i = 0
            while i < len(words) - plen*2 + 1:
                pattern = words[i:i+plen]
                if words[i+plen:i+plen*2] == pattern:
                    # حذف التكرار الأول (يمكن تعديله حسب الحاجة)
                    words = words[:i+plen] + words[i+plen*2:]
                    changed = True
                    break
                i += 1
            if changed:
                break
        text = " ".join(words)
    
    return text.strip()