import os
import shutil
import zipfile
from datetime import datetime
from io import BytesIO
from typing import List, Tuple

from pypdf import PdfReader, PdfWriter
from PIL import Image


def images_to_pdf(image_paths: List[str], output_path: str) -> None:
    images = []
    for path in image_paths:
        img = Image.open(path)
        if img.mode != "RGB":
            img = img.convert("RGB")
        images.append(img)
    
    if not images:
        raise ValueError("No images provided")
    
    images[0].save(output_path, save_all=True, append_images=images[1:])


def combine_pdfs(pdf_paths: List[str], output_path: str) -> None:
    writer = PdfWriter()
    for path in pdf_paths:
        reader = PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
    
    with open(output_path, "wb") as f:
        writer.write(f)


def split_pdf(input_path: str, output_folder: str, as_zip: bool = False) -> List[str]:
    reader = PdfReader(input_path)
    output_files = []
    
    os.makedirs(output_folder, exist_ok=True)
    
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        
        output_path = os.path.join(output_folder, f"page{i + 1}.pdf")
        with open(output_path, "wb") as f:
            writer.write(f)
        output_files.append(output_path)
    
    if as_zip:
        zip_path = os.path.join(os.path.dirname(output_folder), f"{os.path.basename(output_folder)}.zip")
        with zipfile.ZipFile(zip_path, "w") as zf:
            for f in output_files:
                zf.write(f, os.path.basename(f))
        return [zip_path]
    
    return output_files


def parse_page_range(page_range_str: str, max_pages: int) -> Tuple[List[int], str]:
    pages = set()
    parts = page_range_str.split(",")
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        if "-" in part:
            start, end = part.split("-")
            start, end = int(start.strip()), int(end.strip())
            if start < 1 or end > max_pages or start > end:
                return [], f"Invalid range: {part} (1-{max_pages} valid)"
            pages.update(range(start, end + 1))
        else:
            page_num = int(part)
            if page_num < 1 or page_num > max_pages:
                return [], f"Invalid page: {page_num} (1-{max_pages} valid)"
            pages.add(page_num)
    
    return sorted(pages), ""


def extract_pages(input_path: str, page_numbers: List[int], output_path: str) -> None:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    for num in page_numbers:
        writer.add_page(reader.pages[num - 1])
    
    with open(output_path, "wb") as f:
        writer.write(f)


def get_unique_output_folder(base_name: str = "output") -> str:
    today = datetime.now().strftime("%Y%m%d")
    folder_name = f"{base_name}_{today}"
    
    if not os.path.exists(folder_name):
        return folder_name
    
    counter = 1
    while os.path.exists(f"{folder_name}.{counter}"):
        counter += 1
    
    return f"{folder_name}.{counter}"