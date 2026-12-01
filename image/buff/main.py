import requests
import os
import urllib3
import time
import random
from concurrent.futures import ThreadPoolExecutor

# Tắt cảnh báo SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- CẤU HÌNH AN TOÀN ---
BASE_URL = "https://gunny.vcdn.vn/image/buff/{n1}/icon.png"
MAX_WORKERS = 10     # Giảm số luồng xuống để tránh bị block IP
BATCH_SIZE = 100      # Mỗi đợt xử lý 50 ID rồi nghỉ
DELAY_BETWEEN_BATCH = 0.2  # Nghỉ 1.5 giây sau mỗi đợt

# Danh sách User-Agent để giả lập nhiều trình duyệt khác nhau
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0"
]

def download_one(n1):
    folder_name = str(n1)
    file_path = os.path.join(folder_name, "icon.png")

    if os.path.exists(file_path):
        return

    url = BASE_URL.format(n1=n1)
    # Random headers để tránh bị nhận diện bot
    headers = {
        'User-Agent': random.choice(USER_AGENTS),
        'Referer': 'https://gunny.vcdn.vn/',
        'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7'
    }
    
    try:
        # Thêm timeout lớn hơn một chút để tránh rớt gói tin
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        
        if response.status_code == 200:
            if len(response.content) > 500:
                os.makedirs(folder_name, exist_ok=True)
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                print(f" [+] ID {n1}: OK")
        elif response.status_code == 404:
            print(f" [!] ID {n1}: 404")
        elif response.status_code == 403:
            print(f" [!!!] ID {n1}: Bị Server chặn (403 Forbidden). Cần giảm tốc độ!")
    except Exception:
        pass

def main():
    print(f"--- Chế độ an toàn: {MAX_WORKERS} luồng, nghỉ {DELAY_BETWEEN_BATCH}s sau mỗi {BATCH_SIZE} ID ---")
    
    all_ids = list(range(1, 1001))
    
    # Chia nhỏ 1 triệu ID thành các đợt (Batch)
    for i in range(0, len(all_ids), BATCH_SIZE):
        batch = all_ids[i:i + BATCH_SIZE]
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            executor.map(download_one, batch)
        
        # Nghỉ giữa các đợt để server "thở"
        print(f"--- Đã xong đợt đến ID {batch[-1]}. Nghỉ {DELAY_BETWEEN_BATCH}s... ---")
        time.sleep(DELAY_BETWEEN_BATCH)

if __name__ == "__main__":
    main()