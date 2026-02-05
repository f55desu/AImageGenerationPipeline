import openai
from PIL import Image
import base64
from io import BytesIO
from pathlib import Path
import os


ARTICUL = 'W1354708'

from dotenv import load_dotenv

load_dotenv() # Load variables from .env

API_KEY = os.getenv("API_KEY")

# Задаем ключ

def load_images_from_folder(folder_path, max_images=4, extensions=(".jpg", ".jpeg")):
    folder = Path(folder_path)

    # Найдём все файлы с нужными расширениями
    image_paths = [f for f in folder.iterdir() if f.suffix.lower() in extensions]

    # Отсортируем по имени (можно изменить на сортировку по дате)
    image_paths = sorted(image_paths)

    # Возьмём только первые N
    selected_images = image_paths[:max_images]

    return selected_images

def create_collage(image_paths, out_path=f"collage_{ARTICUL}.jpg", size=(1024, 1024)):
    images = [Image.open(p).convert("RGB") for p in image_paths]
    
    n = len(images)
    grid_cols = min(n, 2)
    grid_rows = (n + 1) // 2

    collage = Image.new("RGB", size, color=(255, 255, 255))
    
    cell_width = size[0] // grid_cols
    cell_height = size[1] // grid_rows

    for i, img in enumerate(images):
        img_resized = img.resize((cell_width, cell_height))
        x = (i % grid_cols) * cell_width
        y = (i // grid_cols) * cell_height
        collage.paste(img_resized, (x, y))

    collage.save(out_path)
    return out_path

def encode_image(image_path):
    with open(image_path, "rb") as f:
        img_bytes = f.read()
    return base64.b64encode(img_bytes).decode("utf-8")

def generate_image(image_path, prompt):
    base64_image = encode_image(image_path)

    response = openai.Image.create_variation(
        image=base64.b64decode(base64_image),
        prompt=prompt,
        n=1,
        size="1024x1365"  # Пример для соотношения 3:4
    )

    image_url = response['data'][0]['url']
    return image_url

# Пример использования
PROMPT = """Recreate the sneakers with absolute fidelity — 100% accurate, no AI artifacts. 
Render them worn on slim female legs. Close-up of legs standing on beach sand in stylish 
low-top white canvas sneakers with blue details, legs slightly crossed, dramatic shadow on sand, 
sunny California beach, palm trees in background, ultra-realistic style, shallow depth of field, 
shot from low angle, professional fashion photo, vibrant colors."""

images_path = os.path.join(ARTICUL, "Оригинал")
images_list = load_images_from_folder(images_path)
colage_img = create_collage(images_list)
# image_url = generate_image(colage_img, PROMPT)

# print("Generated image:", image_url)
links = open('logs.log', 'a')
# links.write(f'{ARTICUL} - {image_url}\n')