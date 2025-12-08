import requests
import os

# Usando Picsum com Seed para consistência (Nano Banana Stable Diffusion)
PRODUCTS = [
    {
        "id": 1, 
        "name": "Microscópio da Onisciência", 
        "url": "https://picsum.photos/seed/microscope123/600/400" 
    },
    {
        "id": 2, 
        "name": "Creme de Beleza Zigerion", 
        "url": "https://picsum.photos/seed/cream55/600/400"
    },
    {
        "id": 3, 
        "name": "Tênis de Corrida Relativística", 
        "url": "https://picsum.photos/seed/runningshoes99/600/400"
    },
    {
        "id": 4, 
        "name": "Torradeira do Amor", 
        "url": "https://picsum.photos/seed/toasterlove/600/400"
    },
    {
        "id": 5, 
        "name": "Luvas do Midas Reverso", 
        "url": "https://picsum.photos/seed/goldgloves/600/400"
    }
]

OUTPUT_DIR = "frontend/public/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def download_image(product):
    print(f"Baixando (Picsum): {product['name']}...")
    try:
        response = requests.get(product["url"], timeout=15, allow_redirects=True)
        if response.status_code == 200:
            filename = f"{OUTPUT_DIR}/{product['id']}.jpg"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"OK: {filename}")
        else:
            print(f"Erro {response.status_code}")
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    for p in PRODUCTS:
        download_image(p)