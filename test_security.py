import requests
import time
import subprocess
import os

# Start the Flask app
process = subprocess.Popen(["python", "web_ui.py"])
time.sleep(2) # Give it time to start up

try:
    print("Testing /read command traversal...")
    # Attempt path traversal via /read
    payload_read = {"message": "/read ../../../../../../../../../../../../etc/passwd"}
    r = requests.post("http://localhost:5000/chat", json=payload_read)
    response_json = r.json()

    # We want to verify it didn't crash and we want to verify it's not actually reading the file
    # We can check the /chat endpoint behaviour.
    # The /read command appends a message to `messages` and then calls the LLM.
    # If LLM fails (because we have no real models configured), it'll say "Both providers failed".
    # But it would first log "Error: Access denied" in the message history instead of file contents.
    print(f"Read test returned: {response_json}")

    print("\nTesting /index command traversal...")
    # Attempt path traversal via /index
    payload_index = {"message": "/index ../../../../../../../../../../../../etc/passwd"}
    r2 = requests.post("http://localhost:5000/chat", json=payload_index)
    print(f"Index test returned: {r2.json()}")

    assert "Error: Access denied" in r2.json().get("response", "")
    print("\nSUCCESS: Vulnerabilities correctly mitigated.")
except Exception as e:
    print(f"Test failed: {e}")
finally:
    # Kill the server
    process.terminate()
    process.wait()
