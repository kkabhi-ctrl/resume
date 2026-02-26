import os
import requests
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("ABSTRACT_API_KEY")
print(f"Key loaded: {bool(key)}")

url = f"https://emailvalidation.abstractapi.com/v1/?api_key={key}&email=test@gmail.com"
r = requests.get(url)
print(r.status_code)
print(r.text)
