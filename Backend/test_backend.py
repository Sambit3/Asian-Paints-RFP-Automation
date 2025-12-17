"""
RFP System Backend Diagnostic & Fix Tool
Run this to diagnose and fix connectivity issues
"""

import requests
import json
from pathlib import Path

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def test_backend_connectivity():
    """Test if backend is running and accessible"""
    print_header("🔍 TESTING BACKEND CONNECTIVITY")
    
    endpoints = [
        ("Health Check", "http://localhost:8000/health"),
        ("Get Stats", "http://localhost:8000/stats"),
        ("Get RFPs", "http://localhost:8000/rfps"),
    ]
    
    results = []
    
    for name, url in endpoints:
        try:
            response = requests.get(url, timeout=5)
            status = "✅ PASS" if response.status_code == 200 else f"⚠️  Status {response.status_code}"
            print(f"{name:20} {url:40} {status}")
            results.append((name, True, response.status_code))
        except requests.exceptions.ConnectionError:
            print(f"{name:20} {url:40} ❌ Connection Failed")
            results.append((name, False, "Connection Error"))
        except requests.exceptions.Timeout:
            print(f"{name:20} {url:40} ❌ Timeout")
            results.append((name, False, "Timeout"))
        except Exception as e:
            print(f"{name:20} {url:40} ❌ {str(e)}")
            results.append((name, False, str(e)))
    
    return results

def test_cors_settings():
    """Test CORS configuration"""
    print_header("🌐 TESTING CORS CONFIGURATION")
    
    try:
        response = requests.options(
            "http://localhost:8000/rfps",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET"
            },
            timeout=5
        )
        
        cors_headers = {
            "Access-Control-Allow-Origin": response.headers.get("Access-Control-Allow-Origin"),
            "Access-Control-Allow-Methods": response.headers.get("Access-Control-Allow-Methods"),
            "Access-Control-Allow-Headers": response.headers.get("Access-Control-Allow-Headers"),
        }
        
        print("CORS Headers:")
        for key, value in cors_headers.items():
            status = "✅" if value else "❌"
            print(f"  {status} {key}: {value}")
        
        if cors_headers["Access-Control-Allow-Origin"] in ["http://localhost:3000", "*"]:
            print("\n✅ CORS is properly configured")
            return True
        else:
            print("\n⚠️  CORS may not be properly configured")
            return False
            
    except Exception as e:
        print(f"❌ CORS test failed: {str(e)}")
        return False

def test_file_upload():
    """Test file upload endpoint"""
    print_header("📤 TESTING FILE UPLOAD ENDPOINT")
    
    # Create a minimal test PDF
    test_file_content = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n>>\nendobj\n%%EOF"
    test_file_path = Path("test_rfp.pdf")
    
    try:
        # Write test file
        with open(test_file_path, "wb") as f:
            f.write(test_file_content)
        
        # Test upload
        with open(test_file_path, "rb") as f:
            files = {"file": ("test_rfp.pdf", f, "application/pdf")}
            response = requests.post(
                "http://localhost:8000/rfps/upload",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            print("✅ File upload endpoint is working!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"⚠️  Upload returned status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to upload endpoint")
        return False
    except Exception as e:
        print(f"❌ Upload test failed: {str(e)}")
        return False
    finally:
        # Cleanup
        if test_file_path.exists():
            test_file_path.unlink()

def check_database():
    """Check database status"""
    print_header("💾 CHECKING DATABASE")
    
    db_path = Path("rfp_system.db")
    
    if not db_path.exists():
        print("❌ Database file not found: rfp_system.db")
        print("   Run: python database.py")
        return False
    
    print(f"✅ Database exists: {db_path.absolute()}")
    print(f"   Size: {db_path.stat().st_size / 1024:.2f} KB")
    
    # Check if RFPs exist
    try:
        response = requests.get("http://localhost:8000/rfps", timeout=5)
        rfps = response.json()
        count = len(rfps)
        print(f"   RFPs in database: {count}")
        
        if count == 0:
            print("\n⚠️  Database is empty!")
            print("   Run: python generate_sample_data.py")
            return False
        else:
            print(f"\n✅ Database has {count} RFPs")
            return True
    except Exception as e:
        print(f"❌ Could not query RFPs: {str(e)}")
        return False

def check_required_directories():
    """Check if required directories exist"""
    print_header("📁 CHECKING REQUIRED DIRECTORIES")
    
    dirs = ["rfp_files", "data", "services"]
    all_exist = True
    
    for dir_name in dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"✅ {dir_name}/ exists")
        else:
            print(f"❌ {dir_name}/ missing")
            all_exist = False
    
    return all_exist

def generate_fix_script():
    """Generate a fix script based on findings"""
    print_header("🔧 GENERATING FIX COMMANDS")
    
    print("""
To fix the issues, run these commands in order:

1. Create database and tables:
   python database.py

2. Generate sample RFP data:
   python generate_sample_data.py

3. Generate activity logs:
   python create_sample_logs.py

4. Start the backend server:
   python main.py

5. In a separate terminal, start frontend:
   cd frontend
   npm start

If backend won't start, check for these common issues:
   - Port 8000 already in use: kill the process or change port
   - Missing dependencies: pip install -r requirements.txt
   - Python version: Requires Python 3.8+
""")

def main():
    print("""
╔════════════════════════════════════════════════════════════════╗
║         RFP SYSTEM - BACKEND DIAGNOSTIC TOOL                   ║
║         Checking connectivity and configuration...             ║
╚════════════════════════════════════════════════════════════════╝
""")
    
    # Run all tests
    connectivity_results = test_backend_connectivity()
    cors_ok = test_cors_settings()
    upload_ok = test_file_upload()
    db_ok = check_database()
    dirs_ok = check_required_directories()
    
    # Summary
    print_header("📊 DIAGNOSTIC SUMMARY")
    
    backend_running = any(result[1] for result in connectivity_results)
    
    if backend_running:
        print("✅ Backend is running")
    else:
        print("❌ Backend is NOT running")
        print("   Start it with: python main.py")
    
    if cors_ok:
        print("✅ CORS is configured correctly")
    else:
        print("⚠️  CORS may have issues")
    
    if upload_ok:
        print("✅ File upload is working")
    else:
        print("❌ File upload has issues")
    
    if db_ok:
        print("✅ Database has data")
    else:
        print("⚠️  Database is empty or has issues")
    
    if dirs_ok:
        print("✅ Required directories exist")
    else:
        print("⚠️  Some directories are missing")
    
    # Overall status
    all_ok = backend_running and cors_ok and upload_ok and db_ok and dirs_ok
    
    if all_ok:
        print("\n" + "="*70)
        print("🎉 ALL SYSTEMS OPERATIONAL!")
        print("="*70)
        print("\nYour backend is working correctly.")
        print("If frontend still shows errors, check:")
        print("  1. Frontend is running on http://localhost:3000")
        print("  2. Check browser console for errors (F12)")
        print("  3. Clear browser cache and reload")
    else:
        print("\n" + "="*70)
        print("⚠️  ISSUES DETECTED")
        print("="*70)
        generate_fix_script()
    
    print("\n" + "="*70)
    print("For detailed API docs, visit: http://localhost:8000/docs")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()