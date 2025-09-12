#!/usr/bin/env python3
"""
Simple test to verify all dependencies are working
"""

def test_imports():
    """Test all critical imports"""
    try:
        # Core framework
        import fastapi
        import uvicorn
        import pydantic
        print("✅ FastAPI ecosystem: OK")
        
        # Database
        import sqlalchemy
        print("✅ SQLAlchemy: OK")
        
        # AI
        import openai
        print("✅ OpenAI: OK")
        
        # Data processing
        import pandas
        import numpy
        print("✅ Data processing: OK")
        
        # HTTP
        import httpx
        import requests
        print("✅ HTTP libraries: OK")
        
        # Environment
        import python_dotenv
        print("✅ Environment: OK")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality"""
    try:
        from fastapi import FastAPI
        app = FastAPI()
        
        @app.get("/test")
        def test_endpoint():
            return {"status": "working"}
            
        print("✅ Basic FastAPI app creation: OK")
        return True
        
    except Exception as e:
        print(f"❌ FastAPI test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing AI Skill Gap Analyst Dependencies")
    print("=" * 50)
    
    imports_ok = test_imports()
    functionality_ok = test_basic_functionality()
    
    print("=" * 50)
    if imports_ok and functionality_ok:
        print("🎉 All tests passed! Your environment is ready.")
        print("\nYou can now run:")
        print("python main.py")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
