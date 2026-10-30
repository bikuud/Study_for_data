import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin

import time
import numpy as np
from supabase import create_client
from datetime import datetime, timezone
import os
from dotenv import load_dotenv
load_dotenv(dotenv_path=os.getenv("ENV_FILE", ".env"))

supabase_client=create_client(
     os.environ["SUPABASE_URL"],
     os.environ["SUPABASE_KEY"])

CLIENT_ID=os.environ['CLIENT_ID']
CLIENT_SECRET_KEY=os.environ['CLIENT_SECRET_KEY']


API_URL = "https://naverapihub.apigw.ntruss.com/search/v1/blog" 

headers={'X-NCP-APIGW-API-KEY-ID':CLIENT_ID,
         'X-NCP-APIGW-API-KEY':CLIENT_SECRET_KEY}
keywords=['신혼부부 필수템','신혼부부 필수품','신혼부부 강추템','신혼부부 추천템']
body_data=[]

HEADERS_FOR_CRAWLER = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36")}