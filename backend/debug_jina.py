import requests

url = "https://api.jina.ai/v1/embeddings"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer fake-key"
}
data = {
    "model": "jina-embeddings-v3",
    "input": ["Hello world"]
}

response = requests.post(url, headers=headers, json=data)
print("Status Code:", response.status_code)
print("Response JSON:", response.json())
