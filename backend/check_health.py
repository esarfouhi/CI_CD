import requests
import time

print("Checking backend health on PORT 7860...")
try:
    response = requests.get('http://localhost:7860/api/health')
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")
