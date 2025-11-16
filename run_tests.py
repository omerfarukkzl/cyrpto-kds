#!/usr/bin/env python3
"""
Crypto-DSS Test Çalıştırıcı
Bu script, tüm testleri çalıştırır ve sonuçları raporlar.
"""

import unittest
import sys
import os
import time
from io import StringIO

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_all_tests():
    """Tüm testleri çalıştırır"""
    print("🧪 Crypto-DSS Test Süiti Başlatılıyor...")
    print("=" * 60)
    
    # Test modüllerini yükle
    test_modules = [
        'tests.test_data_collector',
        'tests.test_feature_engineering', 
        'tests.test_model_trainer',
        'tests.test_predictor',
        'tests.test_integration'
    ]
    
    # Test suite oluştur
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    for module_name in test_modules:
        try:
            module = __import__(module_name, fromlist=[''])
            tests = loader.loadTestsFromModule(module)
            suite.addTests(tests)
            print(f"✅ {module_name} yüklendi")
        except ImportError as e:
            print(f"❌ {module_name} yüklenemedi: {e}")
        except Exception as e:
            print(f"⚠️ {module_name} hatası: {e}")
    
    # Test çalıştırıcı
    runner = unittest.TextTestRunner(
        verbosity=2,
        stream=StringIO(),
        descriptions=True,
        failfast=False
    )
    
    # Testleri çalıştır
    start_time = time.time()
    result = runner.run(suite)
    end_time = time.time()
    
    # Sonuçları raporla
    print_test_results(result, end_time - start_time)
    
    return result.wasSuccessful()

def run_specific_tests(test_names):
    """Belirli testleri çalıştırır"""
    print(f"🧪 Belirli Testler Çalıştırılıyor: {', '.join(test_names)}")
    print("=" * 60)
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    for test_name in test_names:
        try:
            if test_name == 'data_collector':
                from tests.test_data_collector import TestDataCollector
                tests = loader.loadTestsFromTestCase(TestDataCollector)
            elif test_name == 'feature_engineering':
                from tests.test_feature_engineering import TestFeatureEngineering
                tests = loader.loadTestsFromTestCase(TestFeatureEngineering)
            elif test_name == 'model_trainer':
                from tests.test_model_trainer import TestModelTrainer
                tests = loader.loadTestsFromTestCase(TestModelTrainer)
            elif test_name == 'predictor':
                from tests.test_predictor import TestCryptoPredictor
                tests = loader.loadTestsFromTestCase(TestCryptoPredictor)
            elif test_name == 'integration':
                from tests.test_integration import TestIntegration
                tests = loader.loadTestsFromTestCase(TestIntegration)
            else:
                print(f"❌ Bilinmeyen test: {test_name}")
                continue
            
            suite.addTests(tests)
            print(f"✅ {test_name} testleri yüklendi")
            
        except Exception as e:
            print(f"❌ {test_name} yüklenemedi: {e}")
    
    # Test çalıştırıcı
    runner = unittest.TextTestRunner(verbosity=2)
    
    # Testleri çalıştır
    start_time = time.time()
    result = runner.run(suite)
    end_time = time.time()
    
    # Sonuçları raporla
    print_test_results(result, end_time - start_time)
    
    return result.wasSuccessful()

def print_test_results(result, duration):
    """Test sonuçlarını yazdırır"""
    print("\n" + "=" * 60)
    print("📊 TEST SONUÇLARI")
    print("=" * 60)
    
    # Genel istatistikler
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped) if hasattr(result, 'skipped') else 0
    passed = total_tests - failures - errors - skipped
    
    print(f"📈 Toplam Test: {total_tests}")
    print(f"✅ Başarılı: {passed}")
    print(f"❌ Başarısız: {failures}")
    print(f"💥 Hata: {errors}")
    print(f"⏭️ Atlanan: {skipped}")
    print(f"⏱️ Süre: {duration:.2f} saniye")
    
    # Başarı oranı
    if total_tests > 0:
        success_rate = (passed / total_tests) * 100
        print(f"🎯 Başarı Oranı: {success_rate:.1f}%")
    
    # Başarısız testler
    if failures:
        print(f"\n❌ BAŞARISIZ TESTLER ({failures}):")
        for test, traceback in result.failures:
            print(f"   • {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    # Hatalı testler
    if errors:
        print(f"\n💥 HATALI TESTLER ({errors}):")
        for test, traceback in result.errors:
            print(f"   • {test}: {traceback.split('Exception:')[-1].strip()}")
    
    # Genel sonuç
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("🎉 TÜM TESTLER BAŞARILI!")
    else:
        print("⚠️ BAZI TESTLER BAŞARISIZ!")
    print("=" * 60)

def main():
    """Ana fonksiyon"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Crypto-DSS Test Çalıştırıcı')
    parser.add_argument('--tests', nargs='+', 
                       choices=['data_collector', 'feature_engineering', 'model_trainer', 'predictor', 'integration'],
                       help='Çalıştırılacak belirli testler')
    parser.add_argument('--all', action='store_true',
                       help='Tüm testleri çalıştır')
    
    args = parser.parse_args()
    
    if args.tests:
        success = run_specific_tests(args.tests)
    elif args.all:
        success = run_all_tests()
    else:
        # Varsayılan: tüm testleri çalıştır
        success = run_all_tests()
    
    # Çıkış kodu
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()




