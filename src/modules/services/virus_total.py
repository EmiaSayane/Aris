"""
Servicio para interactuar con la API de VirusTotal
"""

import aiohttp
from config.settings import VIRUSTOTAL_API_KEY


class VirusTotalService:
    """Cliente para la API de VirusTotal"""

    BASE_URL = "https://www.virustotal.com/api/v3"

    def __init__(self):
        self.api_key = VIRUSTOTAL_API_KEY
        self.headers = {"x-apikey": self.api_key}

    async def analyze_ip(self, ip: str):
        """Analiza una dirección IP"""
        url = f"{self.BASE_URL}/ip_addresses/{ip}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    return await response.json()
                return None

    async def analyze_url(self, url: str):
        """Analiza una URL"""
        api_url = f"{self.BASE_URL}/urls"
        headers = {**self.headers, "Content-Type": "application/x-www-form-urlencoded"}
        data = f"url={url}"
        async with aiohttp.ClientSession() as session:
            async with session.post(api_url, headers=headers, data=data) as response:
                if response.status == 200:
                    return await response.json()
                return None

    async def get_url_report(self, url_id: str):
        """Obtiene el reporte de análisis de una URL"""
        url = f"{self.BASE_URL}/urls/{url_id}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    return await response.json()
                return None
