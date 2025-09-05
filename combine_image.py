# 把 ./finished_img/ 裡的圖片每五張上下合併成一個圖片
# 路徑在 img_path.txt 裡
# 剩餘的圖片(不到五張)也要合併成一張圖片
# 存到 ./combined_img/
from PIL import Image, ImageOps
import os


# 讀取圖片路徑
with open("img_path.txt", "r", encoding="utf-8") as f:
    img_paths = [line.strip() for line in f if line.strip()]

os.makedirs("./combined_img", exist_ok=True)

def pad_to_same_width(img, target_width):
    """把圖片置中補白邊，補到 target_width"""
    if img.width == target_width:
        return img
    # 左右平均補
    delta = target_width - img.width
    pad_left = delta // 2
    pad_right = delta - pad_left
    return ImageOps.expand(img, (pad_left, 0, pad_right, 0), fill=(255, 255, 255))

def combine_images_vertically(images, save_path):
    imgs = [Image.open(p) for p in images]
    
    # 找最大寬度
    max_width = max(img.width for img in imgs)
    # 補齊所有圖片的寬度
    imgs = [pad_to_same_width(img, max_width) for img in imgs]
    
    total_height = sum(img.height for img in imgs)
    
    # 建立新圖
    combined = Image.new("RGB", (max_width, total_height), color=(255, 255, 255))
    
    # 往下貼
    y_offset = 0
    for img in imgs:
        combined.paste(img, (0, y_offset))
        y_offset += img.height
    
    combined.save(save_path)

# 每 5 張為一組
batch_size = 5
for i in range(0, len(img_paths), batch_size):
    batch = img_paths[i:i + batch_size]
    save_name = f"./combined_img/combined_{i//batch_size + 1}.jpg"
    combine_images_vertically(batch, save_name)
    print(f"已輸出 {save_name}")
