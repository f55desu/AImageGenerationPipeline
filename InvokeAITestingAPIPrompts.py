import openai
from PIL import Image
import base64
from io import BytesIO
from pathlib import Path
import os
import requests

ARTICUL = 'W1354708'

INVOKE_API = "http://localhost:9090"
HEADERS = {"Content-Type": "application/json"}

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
    with open(image_path, "rb") as f:
        init_image_bytes = f.read()

    # Сначала загружаем init image
    response = requests.post(
        f"{INVOKE_API}/v1/images/upload",
        files={"image": (os.path.basename(image_path), init_image_bytes)},
    )
    assert response.status_code == 200, f"Upload failed: {response.text}"
    init_image_name = response.json()["name"]

    # Теперь запускаем img2img
    payload = {
        "prompt": prompt,
        "init_image": init_image_name,
        "strength": 0.6,
        "cfg_scale": 7.0,
        "steps": 30,
        "width": 1024,
        "height": 1365,
        "sampler": "euler_a"
    }

    response = requests.post(f"{INVOKE_API}/v1/generate/img2img", json=payload)
    assert response.status_code == 200, f"Generation failed: {response.text}"
    result = response.json()["images"][0]

    # Сохраняем результат
    image_data = requests.get(f"{INVOKE_API}/v1/images/{result['image_name']}").content
    out_path = "result.png"
    with open(out_path, "wb") as f:
        f.write(image_data)
    print("✅ Сохранено:", out_path)

# Пример использования
PROMPT = """Recreate the sneakers with absolute fidelity — 100% accurate, no AI artifacts. 
Render them worn on slim female legs. Close-up of legs standing on beach sand in stylish 
low-top white canvas sneakers with blue details, legs slightly crossed, dramatic shadow on sand, 
sunny California beach, palm trees in background, ultra-realistic style, shallow depth of field, 
shot from low angle, professional fashion photo, vibrant colors."""

images_path = os.path.join(ARTICUL, "Оригинал")
images_list = load_images_from_folder(images_path)
colage_img = create_collage(images_list)
image_url = generate_image(colage_img, PROMPT)

print("Generated image:", image_url)
links = open('logs.log', 'a')
links.write(f'{ARTICUL} - {image_url}\n')