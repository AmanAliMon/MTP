import pandas as pd

def select_contacts(csv_file):
    df = pd.read_csv(csv_file)
    default_websites = ['','{}','instagram.com', 'facebook.com']
    
    filtered_df = df[
        df['Domain'].isna() | 
        (df['Domain'].astype(str).str.strip() == '') | 
        (df['Domain'].isin(default_websites))
    ]
    
    result = filtered_df[['Name', 'Fulladdress', 'Phone']]
    
    return result  

def select_contacts_as_dict(csv_file):
    df = pd.read_csv(csv_file)
    default_websites = ['','{}','instagram.com', 'facebook.com']
    
    filtered_df = df[
        df['Domain'].isna() | 
        (df['Domain'].astype(str).str.strip() == '') | 
        (df['Domain'].isin(default_websites))
    ]
    
    return filtered_df[['Name', 'Fulladdress', 'Phone']].to_dict('records')

