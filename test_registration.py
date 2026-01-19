import requests

URL = "http://127.0.0.1:8081/"

# Test user data
data = {
    "register": "1",
    "username": "testuser",
    "password": "password123"
}

# Send the POST request
response = requests.post(URL, data=data)

# Print the response
print(f"Status Code: {response.status_code}")
print(f"Response URL: {response.url}")
