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