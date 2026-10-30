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

def blog_extractor(start_num=1, target_number=1000, batch_size=100):
    data_dict={}
    
    for keyword in keywords:
        total_data=[]
        
        for start in range(start_num, target_number+1, batch_size):
            params={'query':keyword,
            'display':batch_size,
            'start':start,
            'sort':'date',
            'format':'json'}

            try:
                response=requests.get(
                    API_URL,
                    headers=headers,
                    params=params,
                    timeout=15
                )
                response.raise_for_status()
                items=response.json().get('items',[])
                
                if not items:
                    break
                
                total_data.extend(items)                
            except Exception as e:
                print(e)
                break
        
        data_dict[keyword]=total_data
        
    rows=[]
    for keyword, items in data_dict.items():
        for item in items:
            row=item.copy()
            row['keyword']= keyword
            rows.append(row)
    df=pd.json_normalize(rows)
    if df.empty:
        return df
    
    df=df.drop_duplicates(
        subset=['link'],
        keep='first',
        ignore_index=True
    )
    
    df=df.drop(columns=['description','bloggername','bloggerlink'])
    return df


    
def main():
    try:
        df=blog_extractor()
        
        if df.empty:
            return df
        df_sample=df.iloc[:5,:].copy()      
        df_sample['Content']=df_sample['link'].apply(lambda x: body_text_extractor(x))
        
        saved_count=save_to_supabase(df_sample)
        print(f'전체 작업 완료 :{saved_count}건 저장 처리')
        
    
    except Exception as e:
        print(f"작업 실패: {e}")
        raise

    
if __name__=='__main__':
    main()