import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
VIRUSTOTAL_API_KEY = os.getenv("VIRUSTOTAL_API_KEY")
TENOR_API_KEY = os.getenv("TENOR_API_KEY")

COMMAND_PREFIX = '!'
