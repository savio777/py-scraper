import os
import json
from dotenv import load_dotenv
from google_play_scraper import Sort, reviews
import requests

# Carrega as variáveis do arquivo .env
load_dotenv()

PER_PAGE = int(os.getenv("COUNT_REVIEWS", 5)) # Quantidade de reviews por requisição, com valor padrão de 5

APP_ANDROID_ID = os.getenv("GOOGLE_PLAY_APP_ID")

def get_android_reviews():
    result, continuation_token = reviews(
        APP_ANDROID_ID,
        lang='pt',
        country='br',
        sort=Sort.NEWEST,
        count=PER_PAGE
    )
    
    # Retorna o resultado como JSON para o Laravel capturar
    print('Android Reviews:')
    print(json.dumps(result, default=str))
    print('\n')

APP_IOS_ID = os.getenv("APP_STORE_APP_ID")
URL = f"https://itunes.apple.com/br/rss/customerreviews/id={APP_IOS_ID}/json"

def get_ios_reviews():
    try:
        response = requests.get(URL)
        response.raise_for_status() # Levanta erro se a requisição falhar
        
        data = response.json()
        
        # O RSS da Apple agrupa as reviews dentro de feed -> entry
        entries = data.get('feed', {}).get('entry', [])
        
        # A primeira entrada do RSS geralmente é o cabeçalho do App, não uma review.
        # Vamos filtrar para pegar apenas o que tem conteúdo de avaliação.
        reviews_list = []
        
        for entry in entries:
            # Se não tiver 'im:rating', provavelmente é o metadado do app
            if 'im:rating' in entry:
                review = {
                    'id': entry.get('id', {}).get('label'),
                    'author': entry.get('author', {}).get('name', {}).get('label'),
                    'rating': int(entry.get('im:rating', {}).get('label')),
                    'title': entry.get('title', {}).get('label'),
                    'content': entry.get('content', {}).get('label'),
                    'version': entry.get('im:version', {}).get('label'),
                }
                reviews_list.append(review)

        print('iOS Reviews:')
        print(json.dumps(reviews_list, ensure_ascii=False))
        print('\n')

    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    get_android_reviews()
    get_ios_reviews()