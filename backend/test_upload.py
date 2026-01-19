
import requests
import io

def test_upload():
    url = "http://localhost:8000/upload_resume"
    # Create a simple PDF-like content (just for extension check)
    files = {'file': ('test.pdf', b'%PDF-1.4\n%test content')}
    try:
        print(f"Uploading to {url}...")
        response = requests.post(url, files=files)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_upload()
