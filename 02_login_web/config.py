import os
from dotenv import load_dotenv

load_dotenv()

LOGIN_URL = os.getenv("LOGIN_URL", "https://the-internet.herokuapp.com/login")
USERNAME  = os.getenv("USERNAME")
PASSWORD  = os.getenv("PASSWORD")
