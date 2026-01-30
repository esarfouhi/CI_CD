import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

# Redirect stdout to file
sys.stdout = open('debug_log.txt', 'w')
sys.stderr = sys.stdout

from config import Config
from pipeline import deploy_to_render_real

print("=== DEBUG DEPLOY START ===")
print(f"Current Working Directory: {os.getcwd()}")
print(f"RENDER_API_KEY Configured: {bool(Config.RENDER_API_KEY)}")
if Config.RENDER_API_KEY:
    print(f"RENDER_API_KEY Prefix: {Config.RENDER_API_KEY[:5]}...")
else:
    print("RENDER_API_KEY is MISSING or EMPTY")

print(f"RENDER_OWNER_ID Configured: {bool(Config.RENDER_OWNER_ID)}")
if Config.RENDER_OWNER_ID:
    print(f"RENDER_OWNER_ID: {Config.RENDER_OWNER_ID}")
else:
    print("RENDER_OWNER_ID is MISSING or EMPTY")

print("\nAttempting deployment...")
try:
    url = deploy_to_render_real("debug-test-project", "https://github.com/render-examples/flask-hello-world")
    print(f"\nResult URL: {url}")
    
    if "demo-" in url:
        print("❌ FAILED: Returned DEMO URL (Simulation Mode triggered)")
    else:
        print("✅ SUCCESS: Returned REAL URL")

except Exception as e:
    print(f"❌ EXCEPTION: {e}")
    import traceback
    traceback.print_exc()

print("=== DEBUG DEPLOY END ===")
