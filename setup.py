#!/usr/bin/env python3
"""
Crypto-DSS Kurulum Scripti
Bu script, proje için gerekli ortamı hazırlar.
"""

import subprocess
import sys
import os

def install_requirements():
    """Gerekli paketleri yükler"""
    print("📦 Gerekli paketler yükleniyor...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Tüm paketler başarıyla yüklendi!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Paket yükleme hatası: {e}")
        return False
    return True

def create_directories():
    """Gerekli dizinleri oluşturur"""
    print("📁 Dizin yapısı oluşturuluyor...")
    directories = ['data', 'models', 'src', 'tests', 'logs']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ {directory}/ dizini hazır")
    
    return True

def main():
    """Ana kurulum fonksiyonu"""
    print("🚀 Crypto-DSS Kurulum Başlatılıyor...")
    print("=" * 50)
    
    # Dizinleri oluştur
    if not create_directories():
        print("❌ Dizin oluşturma başarısız!")
        return
    
    # Paketleri yükle
    if not install_requirements():
        print("❌ Paket yükleme başarısız!")
        return
    
    print("=" * 50)
    print("🎉 Kurulum tamamlandı!")
    print("💡 Şimdi 'python train.py' komutunu çalıştırabilirsiniz.")

if __name__ == "__main__":
    main()




