def save_to_supabase(df:pd.DataFrame,
                     table_name :str='blog_DB',
                     batch_size:int=100) -> int:
    if batch_size<=0:
        raise ValueError('batch size는 1 이상이어야 합니다.')
    
    if df is None or df.empty:
        print('저장할 데이터가 없습니다.')
        return 0
    
    save_df=df.copy().rename(columns={"Content":'content'})
    
    save_df=save_df.dropna(subset=['link', 'content'])
    save_df=save_df[
        save_df['link'].str.strip().ne("")
        & save_df['content'].str.strip().ne("")
    ].copy()
    
    save_df=save_df.drop_duplicates(subset='link')
    
    if save_df.empty:
        print('본문 수집에 성공한 데이터가 없습니다.')
        return 0
    
    save_df['postdate']=(
        pd.to_datetime(
            save_df['postdate'],
            format='%Y%m%d',
            errors='raise'
        )
    ).dt.strftime('%Y-%m-%d')
    
    save_df['crawled_at']=datetime.now(timezone.utc).isoformat()
    
    save_df=save_df.astype(object).where(
        pd.notna(save_df), None
    )
    
    rows=save_df.to_dict(orient='records')
    
    print(
        f'전체{len(df)}건/저장 대상{len(rows)}건/'
        f'제외{len(df)-len(rows)}건'
    )
    
    saved_count=0
    
    for start in range(0, len(rows), batch_size):
        batch=rows[start:start+batch_size]
        
        try:
            (
                supabase_client
                .table(table_name)
                .upsert(batch, on_conflict='link')
                .execute()
            )
            
        except Exception as e:
            print(
                f'저장 실패: {start+1}~{start+len(batch)}번쨰 데이터/'
                f'앞서 저장 완료한 건수 :{saved_count}'
            )
            
            raise RuntimeError(
                f'Supabase 적재 실패 :{table_name}'
            ) from e
        saved_count+=len(batch)
        print(f'저장 완료:{saved_count}/{len(rows)}건')
        
    return saved_count