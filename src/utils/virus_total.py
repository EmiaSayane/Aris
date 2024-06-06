import requests
from config.settings.py import VIRUSTOTAL_API_KEY

def analyze_ip(ip):
    url = f"https://www.virustotal.com/api/v3/ip_addresses/{ip}"
    headers = {"x-apikey": VIRUSTOTAL_API_KEY}
    response = requests.get(url, headers=headers)
    return response.json()

def analyze_url(url):
    url = f"https://www.virustotal.com/api/v3/urls/{url}"
    headers = {"x-apikey": VIRUSTOTAL_API_KEY}
    response = requests.get(url, headers=headers)
    return response.json()
