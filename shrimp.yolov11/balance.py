import os, glob, shutil, random

# Đường dẫn thư mục train
ROOT = "/home/thinhbq/shrimp/shrimp_yolo11/all"
IMG_DIR = os.path.join(ROOT, "images")
LBL_DIR = os.path.join(ROOT, "labels")
TARGET = 528  # muốn infected ≈ normal

# Hỗ trợ nhiều định dạng ảnh
exts = (".jpg", ".jpeg", ".png", ".bmp", ".JPG", ".PNG", ".JPEG")

# 1️⃣ Lấy danh sách các nhãn có class 0 (tôm bệnh)
infected = []
for lf in glob.glob(os.path.join(LBL_DIR, "*.txt")):
    with open(lf, "r") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    if any(ln.split()[0] == "0" for ln in lines):
        infected.append(lf)

cur = len(infected)
print(f"[INFO] Found infected labels: {cur}")
if cur == 0:
    raise SystemExit("[ERROR] Không có nhãn infected (class 0).")

# 2️⃣ Tính số bản cần thêm
need = max(0, TARGET - cur)
print(f"[INFO] Need to add: {need}")

if need == 0:
    print("[INFO] Đã đủ infected. Không cần oversample.")
    raise SystemExit(0)

# 3️⃣ Lặp ngẫu nhiên để thêm cho đủ
random.shuffle(infected)
idx = 0
added = 0

def find_image(base):
    for ext in exts:
        p = os.path.join(IMG_DIR, base + ext)
        if os.path.exists(p):
            return p
    return None

while added < need:
    lf = infected[idx % cur]
    base = os.path.splitext(os.path.basename(lf))[0]
    img = find_image(base)
    if not img:
        print(f"[WARN] Không tìm thấy ảnh cho: {lf}")
        idx += 1
        continue

    # Tạo tên file mới tránh trùng
    while True:
        new_base = f"{base}_aug{random.randint(1, 999999)}"
        img_ext = os.path.splitext(img)[1]
        new_img = os.path.join(IMG_DIR, f"{new_base}{img_ext}")
        new_lbl = os.path.join(LBL_DIR, f"{new_base}.txt")
        if not os.path.exists(new_img) and not os.path.exists(new_lbl):
            break

    shutil.copy2(img, new_img)
    shutil.copy2(lf, new_lbl)
    added += 1
    idx += 1
    if added % 50 == 0:
        print(f"[INFO] Added {added}/{need}")

print(f"[DONE] Added {added} copies. Infected ≈ {cur + added} (target {TARGET}).")
