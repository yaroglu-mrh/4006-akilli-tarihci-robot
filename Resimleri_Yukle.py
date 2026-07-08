import os
import shutil

# Görsellerin kaynak ve hedef yolları
img_dir = "frontend/img"
if not os.path.exists(img_dir):
    os.makedirs(img_dir)

source_base = r"C:\Users\USER\.gemini\antigravity\brain\dcaa7a11-0922-4f9a-87ad-dbced9a43f47"
mappings = {
    "istanbul_fethi_card_1778878369019.png": "s1.png",
    "milli_mucadele_card_1778878382061.png": "s2.png",
    "gobeklitepe_card_1778878399319.png": "s3.png",
    "islam_tarihi_bagdat_card_1778878413227.png": "s4.png"
}

for src_name, dest_name in mappings.items():
    src_path = os.path.join(source_base, src_name)
    dest_path = os.path.join(img_dir, dest_name)
    try:
        shutil.copy(src_path, dest_path)
        print(f"Kopyalandı: {dest_name}")
    except Exception as e:
        print(f"Hata ({dest_name}): {e}")

# Logo Kopyalamaları
logo_base = r"C:\Users\USER\.gemini\antigravity\brain\0d348c2e-f5fa-4a73-a686-6dce92d976a4"
logo_mappings = {
    "media__1779352108712.png": "logo_left.png",
    "media__1779352108073.png": "logo_right.png"
}

for src_name, dest_name in logo_mappings.items():
    src_path = os.path.join(logo_base, src_name)
    if dest_name == "logo_left.png" and not os.path.exists(src_path):
        src_path = os.path.join(logo_base, "media__1779349628246.png")
    dest_path = os.path.join(img_dir, dest_name)
    try:
        if os.path.exists(src_path):
            shutil.copy(src_path, dest_path)
            print(f"Kopyalandı: {dest_name}")
    except Exception as e:
        print(f"Hata ({dest_name}): {e}")

print("\nGörsel kurulumu tamamlandı. Sayfayı Ctrl+Shift+R ile yenileyin.")
