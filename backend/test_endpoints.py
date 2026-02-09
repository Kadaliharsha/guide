"""
Quick test script to verify interview endpoints are registered.
Run this to check if endpoints are available.
"""
import sys
sys.path.insert(0, '.')

try:
    from app.api import app
    
    # Check if interview endpoints are registered
    interview_routes = [route for route in app.routes if hasattr(route, 'path') and 'interview' in route.path]
    
    if interview_routes:
        print("✅ Interview endpoints found:")
        for route in interview_routes:
            methods = getattr(route, 'methods', set())
            print(f"  {list(methods)[0] if methods else 'GET'} {route.path}")
    else:
        print("❌ No interview endpoints found!")
        print("\nAll registered routes:")
        for route in app.routes:
            if hasattr(route, 'path'):
                methods = getattr(route, 'methods', set())
                print(f"  {list(methods)[0] if methods else 'GET'} {route.path}")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

