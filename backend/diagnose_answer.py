
import requests
import json

def diagnose():
    base_url = "http://localhost:8000"
    
    # 1. Upload mock resume
    print("Step 1: Uploading resume...")
    files = {'file': ('test.pdf', b'%PDF-1.4\n%test content')}
    res = requests.post(f"{base_url}/upload_resume", files=files)
    if res.status_code != 200:
        print(f"Upload failed: {res.text}")
        return
    session_id = res.json()['session_id']
    print(f"Session ID: {session_id}")
    
    # 2. Upload JD
    print("\nStep 2: Uploading JD...")
    jd_data = {"job_description": "We need a Python developer who knows React."}
    res = requests.post(f"{base_url}/upload_jd?session_id={session_id}", json=jd_data)
    if res.status_code != 200:
        print(f"JD failed: {res.text}")
        return
        
    # 3. Start Interview
    print("\nStep 3: Starting interview...")
    res = requests.post(f"{base_url}/start_interview", json={"session_id": session_id})
    if res.status_code != 200:
        print(f"Start failed: {res.text}")
        return
    first_question = res.json()['question']
    print(f"Question: {first_question}")
    
    # 4. Submit Answer (This is failing for user)
    print("\nStep 4: Submitting answer...")
    answer_data = {"session_id": session_id, "answer": "I have 5 years of experience in Python and 3 years in React."}
    res = requests.post(f"{base_url}/answer", json=answer_data)
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")

if __name__ == "__main__":
    diagnose()
