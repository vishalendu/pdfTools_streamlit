import os
import tempfile

import streamlit as st
from pypdf import PdfReader

from utils import (
    combine_pdfs,
    extract_pages,
    get_unique_output_folder,
    images_to_pdf,
    parse_page_range,
    split_pdf,
)


def reset_tab(tab_name):
    if tab_name == "img":
        st.session_state.img_uploader_key += 1
    elif tab_name == "combine":
        st.session_state.combine_uploader_key += 1
    elif tab_name == "split":
        st.session_state.split_uploader_key += 1
    elif tab_name == "extract":
        st.session_state.extract_uploader_key += 1
    st.rerun()


if "img_uploader_key" not in st.session_state:
    st.session_state.img_uploader_key = 0
if "combine_uploader_key" not in st.session_state:
    st.session_state.combine_uploader_key = 0
if "split_uploader_key" not in st.session_state:
    st.session_state.split_uploader_key = 0
if "extract_uploader_key" not in st.session_state:
    st.session_state.extract_uploader_key = 0


st.set_page_config(page_title="PDF Tools", layout="centered")
st.title("PDF Tools")

tab1, tab2, tab3, tab4 = st.tabs(["Image to PDF", "Combine PDFs", "Split PDF", "Extract Pages"])

with tab1:
    st.header("Convert Images to PDF")
    image_files = st.file_uploader(
        "Select images (jpg, jpeg, png)",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        key=f"image_uploader_{st.session_state.img_uploader_key}",
    )
    
    if image_files:
        st.write(f"Selected {len(image_files)} image(s)")
        save_folder = st.text_input("Output folder (leave empty for default)", key="folder_img")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Save as PDF", key="save_img"):
                folder = save_folder.strip() if save_folder else get_unique_output_folder()
                if folder:
                    temp_dir = tempfile.mkdtemp()
                    temp_paths = []
                    
                    for f in image_files:
                        path = os.path.join(temp_dir, f.name)
                        with open(path, "wb") as fp:
                            fp.write(f.getvalue())
                        temp_paths.append(path)
                    
                    output_path = os.path.join(folder, "images_merged.pdf")
                    os.makedirs(folder, exist_ok=True)
                    images_to_pdf(temp_paths, output_path)
                    
                    for p in temp_paths:
                        os.remove(p)
                    os.rmdir(temp_dir)
                    
                    st.success(f"Saved to: {output_path}")
                    reset_tab("img")
                else:
                    st.warning("No folder specified")
        
        with col2:
            if st.button("Reset", key="reset_img"):
                reset_tab("img")

with tab2:
    st.header("Combine Multiple PDFs")
    pdf_files = st.file_uploader(
        "Select PDF files to combine",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"pdf_uploader_{st.session_state.combine_uploader_key}",
    )
    
    if pdf_files:
        st.write(f"Selected {len(pdf_files)} PDF(s)")
        save_folder = st.text_input("Output folder (leave empty for default)", key="folder_combine")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Save Combined PDF", key="save_combine"):
                folder = save_folder.strip() if save_folder else get_unique_output_folder()
                if folder:
                    temp_dir = tempfile.mkdtemp()
                    temp_paths = []
                    
                    for f in pdf_files:
                        path = os.path.join(temp_dir, f.name)
                        with open(path, "wb") as fp:
                            fp.write(f.getvalue())
                        temp_paths.append(path)
                    
                    output_path = os.path.join(folder, "combined.pdf")
                    os.makedirs(folder, exist_ok=True)
                    combine_pdfs(temp_paths, output_path)
                    
                    for p in temp_paths:
                        os.remove(p)
                    os.rmdir(temp_dir)
                    
                    st.success(f"Saved to: {output_path}")
                    reset_tab("combine")
                else:
                    st.warning("No folder specified")
        
        with col2:
            if st.button("Reset", key="reset_combine"):
                reset_tab("combine")

with tab3:
    st.header("Split PDF into Separate Pages")
    split_file = st.file_uploader(
        "Select a PDF to split",
        type=["pdf"],
        key=f"split_uploader_{st.session_state.split_uploader_key}",
    )
    
    if split_file:
        st.write(f"Selected: {split_file.name}")
        
        save_option = st.radio("Save as:", ["Separate PDF files", "ZIP with PDF files"])
        save_folder = st.text_input("Output folder (leave empty for default)", key="folder_split")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Save", key="save_split"):
                folder = save_folder.strip() if save_folder else get_unique_output_folder()
                if folder:
                    temp_path = os.path.join(tempfile.gettempdir(), split_file.name)
                    with open(temp_path, "wb") as fp:
                        fp.write(split_file.getvalue())
                    
                    as_zip = save_option == "ZIP with PDF files"
                    os.makedirs(folder, exist_ok=True)
                    output_files = split_pdf(temp_path, folder, as_zip=as_zip)
                    
                    os.remove(temp_path)
                    
                    st.success(f"Saved {len(output_files)} file(s) to: {folder}")
                    reset_tab("split")
                else:
                    st.warning("No folder specified")
        
        with col2:
            if st.button("Reset", key="reset_split"):
                reset_tab("split")

with tab4:
    st.header("Extract Specific Pages")
    extract_file = st.file_uploader(
        "Select a PDF",
        type=["pdf"],
        key=f"extract_uploader_{st.session_state.extract_uploader_key}",
    )
    
    if extract_file:
        temp_path = os.path.join(tempfile.gettempdir(), extract_file.name)
        with open(temp_path, "wb") as fp:
            fp.write(extract_file.getvalue())
        
        reader = PdfReader(temp_path)
        max_pages = len(reader.pages)
        st.write(f"PDF has {max_pages} page(s)")
        
        page_range = st.text_input("Enter page range (e.g., 1,3,5-10)", key="page_range")
        save_folder = st.text_input("Output folder (leave empty for default)", key="folder_extract")
        
        if page_range:
            pages, error = parse_page_range(page_range, max_pages)
            
            if error:
                st.error(error)
            elif pages:
                st.write(f"Extracting pages: {pages}")
                
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Save Extracted PDF", key="save_extract"):
                        folder = save_folder.strip() if save_folder else get_unique_output_folder()
                        if folder:
                            output_path = os.path.join(folder, "extracted_pages.pdf")
                            os.makedirs(folder, exist_ok=True)
                            extract_pages(temp_path, pages, output_path)
                            
                            os.remove(temp_path)
                            
                            st.success(f"Saved to: {output_path}")
                            reset_tab("extract")
                        else:
                            st.warning("No folder specified")
                
                with col2:
                    if st.button("Reset", key="reset_extract"):
                        os.remove(temp_path)
                        reset_tab("extract")
            else:
                st.error("No valid pages specified")