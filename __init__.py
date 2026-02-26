import torch
import numpy as np
from PIL import Image, ImageOps
from pathlib import Path
import math

# ==================== OLD NODE (v01) - unchanged ====================
class RKMultiImageV01:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "main_folder": ("STRING", {"default": "", "multiline": False, "placeholder": "C:/Users/Admin/Desktop/my_images"}),
                "subfolder": ("STRING", {"default": "", "multiline": False, "placeholder": "system (leave empty = use main_folder)"}),
                "resize_mode": (["none", "resize_to_first", "exact_square", "longest_side"], {"default": "longest_side"}),
                "target_size": ("INT", {"default": 1024, "min": 64, "max": 16384, "step": 8}),
                "interpolation": (["nearest", "bilinear", "bicubic", "lanczos"], {"default": "lanczos"}),
                "grid_columns": ("INT", {"default": 0, "min": 0, "max": 20, "step": 1, "tooltip": "0 = auto square grid | 1 = one long row | 4 = 4 columns etc."}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("single_image",)
    FUNCTION = "create_single_image"
    CATEGORY = "Rk Nodes"

    def create_single_image(self, main_folder: str, subfolder: str, resize_mode: str, target_size: int,
                           interpolation: str, grid_columns: int):
        # ... (same code as you already have - I kept it identical)
        if not main_folder or not main_folder.strip():
            raise ValueError("❌ Main folder cannot be empty!")
        base = Path(main_folder.strip()).resolve()
        full_path = (base / subfolder.strip()) if subfolder and subfolder.strip() else base
        if not full_path.exists() or not full_path.is_dir():
            raise ValueError(f"❌ Folder not found: {full_path}")
        extensions = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff'}
        image_files = sorted([f for f in full_path.iterdir() if f.is_file() and f.suffix.lower() in extensions], key=lambda x: x.name.lower())
        if not image_files:
            raise ValueError(f"❌ No images found in: {full_path}")

        print(f"🔄 RKMultiImageV01 → Found {len(image_files)} images → creating ONE single grid image")
        interp_map = {"nearest": Image.NEAREST, "bilinear": Image.BILINEAR, "bicubic": Image.BICUBIC, "lanczos": Image.LANCZOS}
        pil_interp = interp_map[interpolation]
        pil_images = []
        target_w = target_h = None
        for img_path in image_files:
            try:
                with Image.open(img_path) as img:
                    img = ImageOps.exif_transpose(img).convert("RGB")
                    if resize_mode == "resize_to_first":
                        if target_w is None:
                            target_w, target_h = img.size
                        else:
                            if img.size != (target_w, target_h):
                                img = img.resize((target_w, target_h), pil_interp)
                    elif resize_mode == "exact_square":
                        img = img.resize((target_size, target_size), pil_interp)
                    elif resize_mode == "longest_side":
                        scale = target_size / max(img.size)
                        new_w = int(img.width * scale)
                        new_h = int(img.height * scale)
                        img = img.resize((new_w, new_h), pil_interp)
                        left = (new_w - target_size) // 2
                        top = (new_h - target_size) // 2
                        img = img.crop((left, top, left + target_size, top + target_size))
                    pil_images.append(img)
            except Exception as e:
                print(f"⚠️ Failed {img_path.name}: {e}")
        if not pil_images:
            raise ValueError("❌ Could not load any images!")

        n = len(pil_images)
        cols = math.ceil(math.sqrt(n)) if grid_columns == 0 else grid_columns
        rows = math.ceil(n / cols)
        w, h = pil_images[0].size
        grid_img = Image.new('RGB', (cols * w, rows * h), color=(0, 0, 0))
        for idx, img in enumerate(pil_images):
            x = (idx % cols) * w
            y = (idx // cols) * h
            grid_img.paste(img, (x, y))

        arr = np.array(grid_img).astype(np.float32) / 255.0
        tensor = torch.from_numpy(arr)[None, ...]
        print(f"✅ RKMultiImageV01 → Created single grid image: {tensor.shape} | {cols}×{rows}")
        return (tensor,)


# ==================== NEW NODE (v02) - your request ====================
class RKMultiImageV02:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "main_folder": ("STRING", {"default": "", "multiline": False, "placeholder": "C:/Users/Admin/Desktop/my_images"}),
                "subfolder": ("STRING", {"default": "", "multiline": False, "placeholder": "system (leave empty = use main_folder)"}),
                "resize_mode": (["none", "resize_to_first", "exact_square", "longest_side"], {"default": "longest_side"}),
                "target_size": ("INT", {"default": 1024, "min": 64, "max": 16384, "step": 8}),
                "interpolation": (["nearest", "bilinear", "bicubic", "lanczos"], {"default": "lanczos"}),
                "grid_columns": ("INT", {"default": 0, "min": 0, "max": 20, "step": 1, "tooltip": "0 = auto square grid"}),
            }
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE")
    RETURN_NAMES = ("single_image", "image_01", "image_02", "image_03", "image_04", "image_05",
                    "image_06", "image_07", "image_08", "image_09", "image_10")
    FUNCTION = "create_multi_output"
    CATEGORY = "Rk Nodes"

    def create_multi_output(self, main_folder: str, subfolder: str, resize_mode: str, target_size: int,
                           interpolation: str, grid_columns: int):
        # Same loading logic as v01
        if not main_folder or not main_folder.strip():
            raise ValueError("❌ Main folder cannot be empty!")
        base = Path(main_folder.strip()).resolve()
        full_path = (base / subfolder.strip()) if subfolder and subfolder.strip() else base
        if not full_path.exists() or not full_path.is_dir():
            raise ValueError(f"❌ Folder not found: {full_path}")
        extensions = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff'}
        image_files = sorted([f for f in full_path.iterdir() if f.is_file() and f.suffix.lower() in extensions], key=lambda x: x.name.lower())
        if not image_files:
            raise ValueError(f"❌ No images found in: {full_path}")

        print(f"🔄 RKMultiImageV02 → Found {len(image_files)} images → creating single grid + 10 individual outputs")

        interp_map = {"nearest": Image.NEAREST, "bilinear": Image.BILINEAR, "bicubic": Image.BICUBIC, "lanczos": Image.LANCZOS}
        pil_interp = interp_map[interpolation]
        pil_images = []
        target_w = target_h = None
        for img_path in image_files:
            try:
                with Image.open(img_path) as img:
                    img = ImageOps.exif_transpose(img).convert("RGB")
                    if resize_mode == "resize_to_first":
                        if target_w is None: target_w, target_h = img.size
                        else:
                            if img.size != (target_w, target_h):
                                img = img.resize((target_w, target_h), pil_interp)
                    elif resize_mode == "exact_square":
                        img = img.resize((target_size, target_size), pil_interp)
                    elif resize_mode == "longest_side":
                        scale = target_size / max(img.size)
                        new_w = int(img.width * scale)
                        new_h = int(img.height * scale)
                        img = img.resize((new_w, new_h), pil_interp)
                        left = (new_w - target_size) // 2
                        top = (new_h - target_size) // 2
                        img = img.crop((left, top, left + target_size, top + target_size))
                    pil_images.append(img)
            except Exception as e:
                print(f"⚠️ Failed {img_path.name}: {e}")

        if not pil_images:
            raise ValueError("❌ Could not load any images!")

        # Create single grid (same as v01)
        n = len(pil_images)
        cols = math.ceil(math.sqrt(n)) if grid_columns == 0 else grid_columns
        rows = math.ceil(n / cols)
        w, h = pil_images[0].size
        grid_img = Image.new('RGB', (cols * w, rows * h), color=(0, 0, 0))
        for idx, img in enumerate(pil_images):
            x = (idx % cols) * w
            y = (idx // cols) * h
            grid_img.paste(img, (x, y))
        arr = np.array(grid_img).astype(np.float32) / 255.0
        single_tensor = torch.from_numpy(arr)[None, ...]

        # Create 10 individual outputs (black if no more images)
        outputs = [single_tensor]
        for i in range(10):
            if i < len(pil_images):
                arr = np.array(pil_images[i]).astype(np.float32) / 255.0
                tensor = torch.from_numpy(arr)[None, ...]
            else:
                # Black image of same size
                black = np.zeros((h, w, 3), dtype=np.float32)
                tensor = torch.from_numpy(black)[None, ...]
            outputs.append(tensor)

        print(f"✅ RKMultiImageV02 → single_image + 10 individual images ready")
        return tuple(outputs)


# ==================== Register BOTH nodes ====================
NODE_CLASS_MAPPINGS = {
    "RKMultiImageV01": RKMultiImageV01,
    "RKMultiImageV02": RKMultiImageV02
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RKMultiImageV01": "RK multi image_v01",
    "RKMultiImageV02": "RK multi image_v02"
}

print("🚀 Rk_multi_image_v01 folder loaded with v01 + v02 successfully!")