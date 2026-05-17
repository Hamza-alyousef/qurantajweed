# src/features/extract_mfcc.py
import os
import numpy as np
import librosa
import joblib
import soundfile as sf
from pathlib import Path

def extract_mfcc(audio_path, target_sr=16000, n_mfcc=40, hop_length=512):
    y, original_sr = librosa.load(audio_path, sr=target_sr)
    if original_sr != target_sr:
        print(f"🔄 إعادة المعاينة: {original_sr} Hz → {target_sr} Hz")
    else:
        print(f"🎵 استخدام التردد: {original_sr} Hz")
    
    mfcc = librosa.feature.mfcc(y=y, sr=target_sr, n_mfcc=n_mfcc, hop_length=hop_length)
    mfcc_delta = librosa.feature.delta(mfcc)
    mfcc_delta2 = librosa.feature.delta(mfcc, order=2)
    
    features = np.vstack([mfcc, mfcc_delta, mfcc_delta2]).T
    return features, original_sr, y, target_sr

def resample_and_save(audio_path, output_path, target_sr=16000):
    y, original_sr = librosa.load(audio_path, sr=target_sr)
    sf.write(output_path, y, target_sr)
    print(f"💾 تم حفظ النسخة المعاد معاينتها: {output_path} ({target_sr} Hz)")

if __name__ == "__main__":
    print("🚀 بدء تشغيل الكود...")
    
    current_dir = Path(__file__).parent
    project_dir = current_dir.parent.parent
    audio_file = project_dir / "data" / "audio" / "raw" / "Ekhlas.wav"
    
    print(f"📁 البحث عن الملف في: {audio_file}")
    
    processed_dir = project_dir / "data" / "audio" / "processed"
    os.makedirs(processed_dir, exist_ok=True)
    
    features_output = processed_dir / "Ekhlas_features_16k.pkl"
    resampled_audio_output = processed_dir / "Ekhlas_16k.wav"
    
    if audio_file.exists():
        print("✅ تم العثور على الملف")
        features, original_sr, y, new_sr = extract_mfcc(str(audio_file), target_sr=16000)
        joblib.dump(features, features_output)
        resample_and_save(str(audio_file), str(resampled_audio_output), target_sr=16000)
        
        print(f"\n✅ تم الاستخراج بنجاح!")
        print(f"   - التردد الأصلي: {original_sr} Hz")
        print(f"   - التردد المستخدم: {new_sr} Hz")
        print(f"   - شكل الخصائص: {features.shape}")
        print(f"📁 حفظ الخصائص في: {features_output}")
    else:
        print(f"❌ الملف غير موجود: {audio_file}")
        print("\nالمجلدات الموجودة حالياً:")
        os.system("dir data\\audio\\raw 2>nul || echo مجلد raw غير موجود")