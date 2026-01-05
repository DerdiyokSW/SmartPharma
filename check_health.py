#!/usr/bin/env python3
"""
SmartPharma Proje Sağlık Kontrolü
Tüm bileşenlerin doğru yapılandırılıp çalışmaya hazır olup olmadığını kontrol eder
"""

import sys
import os
import json
from pathlib import Path

def check_file_exists(path, description):
    """Bir dosyanın var olup olmadığını ve okunabilir olup olmadığını kontrol et."""
    if os.path.exists(path):
        print(f"✅ {description}: {path}")
        return True
    else:
        print(f"❌ {description}: {path} (BULUNAMADI)")
        return False

def check_directory_exists(path, description):
    """Bir dizinin var olup olmadığını kontrol et."""
    if os.path.isdir(path):
        print(f"✅ {description}: {path}")
        return True
    else:
        print(f"❌ {description}: {path} (BULUNAMADI)")
        return False

def check_python_packages():
    """Gerekli Python paketlerinin yüklü olup olmadığını kontrol et."""
    required_packages = [
        'fastapi',
        'sqlalchemy',
        'pydantic',
        'alembic',
        'pytest',
    ]
    
    print("\n📦 Python paketleri kontrol ediliyor...")
    all_installed = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (YÜKLÜ DEĞİL)")
            all_installed = False
    
    return all_installed

def check_project_structure():
    """Proje yapısının doğru olup olmadığını kontrol et."""
    print("\n📁 Checking project structure...")
    
    checks = [
        ('backend/app/main.py', 'Backend main.py'),
        ('backend/app/db/models.py', 'Database models'),
        ('backend/app/routers/auth.py', 'Auth router'),
        ('backend/app/routers/products.py', 'Products router'),
        ('backend/app/routers/stock.py', 'Stock router'),
        ('backend/app/routers/alerts.py', 'Alerts router'),
        ('backend/app/services/idempotency.py', 'Idempotency service'),
        ('backend/app/services/alert_service.py', 'Alert service'),
        ('backend/app/services/trend_service.py', 'Trend service'),
        ('backend/app/services/ai_service.py', 'AI service'),
        ('backend/app/db/alembic/env.py', 'Alembic environment'),
        ('backend/app/tests/conftest.py', 'Test configuration'),
        ('backend/requirements.txt', 'Backend requirements'),
        ('frontend/src/main.jsx', 'Frontend main.jsx'),
        ('frontend/src/App.jsx', 'Frontend App.jsx'),
        ('frontend/src/pages/Dashboard.jsx', 'Dashboard page'),
        ('frontend/src/pages/Login.jsx', 'Login page'),
        ('frontend/src/context/AuthContext.jsx', 'Auth context'),
        ('frontend/package.json', 'Frontend package.json'),
        ('frontend/.env', 'Frontend environment file'),
        ('docker-compose.yml', 'Docker Compose configuration'),
        ('.env.example', 'Environment example'),
    ]
    
    results = []
    for file_path, description in checks:
        results.append(check_file_exists(file_path, description))
    
    return all(results)

def check_docker():
    """Docker'ın yüklü olup olmadığını kontrol et."""
    print("\n🐳 Docker kontrol ediliyor...")
    
    try:
        import subprocess
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker: {result.stdout.strip()}")
            return True
    except:
        pass
    
    print("❌ Docker: YÜKLÜ DEĞİL veya PATH'te DEĞİL")
    return False

def check_nodejs():
    """Node.js'in yüklü olup olmadığını kontrol et."""
    print("\n📦 Node.js kontrol ediliyor...")
    
    try:
        import subprocess
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js: {result.stdout.strip()}")
            return True
    except:
        pass
    
    print("⚠️  Node.js: YÜKLÜ DEĞİL (frontend geliştirme için gerekli)")
    return False

def main():
    """Tüm sağlık kontrollerini çalıştır."""
    print("=" * 50)
    print("🏥 SmartPharma Proje Sağlık Kontrolü")
    print("=" * 50)
    
    # Proje kök dizinine geç
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    results = {
        'project_structure': check_project_structure(),
        'python_packages': check_python_packages(),
        'docker': check_docker(),
        'nodejs': check_nodejs(),
    }
    
    print("\n" + "=" * 50)
    print("📊 Sağlık Kontrolü Özeti")
    print("=" * 50)
    
    total_checks = len(results)
    passed_checks = sum(1 for v in results.values() if v)
    
    print(f"\nBaşarılı: {passed_checks}/{total_checks}")
    
    if passed_checks == total_checks:
        print("\n✅ Tüm kontroller başarılı! Proje çalışmaya hazır.")
        print("\nSonraki adımlar:")
        print("1. Backend: cd backend && python -m uvicorn app.main:app --reload")
        print("2. Frontend: cd frontend && npm run dev")
        print("3. Ya da Docker kullan: docker-compose up -d")
        return 0
    else:
        print("\n⚠️  Bazı kontroller başarısız. Lütfen yukarıdaki sorunları düzeltin.")
        print("\nKurulum talimatları için SETUP_GUIDE.md dosyasına bakın")
        return 1

if __name__ == "__main__":
    sys.exit(main())
