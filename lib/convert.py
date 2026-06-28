import os
from PIL import Image
try:
    from docx2pdf import convert
except ImportError:
    convert = None

def convert_images_to_pdf(image_paths: list[str], output_filename: str = None, output_folder: str = None):
    """
    Converts a list of images to a single PDF file.
    """
    if not image_paths:
        return "Error: No images provided."
    
    # Verify all files exist
    valid_images = []
    for img_path in image_paths:
        if os.path.isfile(img_path):
            valid_images.append(img_path)
        else:
            print(f"Warning: Image file not found: {img_path}")
            
    if not valid_images:
        return "Error: No valid image files found."

    if not output_folder:
        output_folder = os.path.dirname(valid_images[0])
    
    if not output_filename:
        output_filename = os.path.splitext(os.path.basename(valid_images[0]))[0] + ".pdf"
        
    output_path = os.path.join(output_folder, output_filename)
    
    try:
        # Open first image
        first_image = Image.open(valid_images[0]).convert('RGB')
        
        # Open remaining images
        other_images = []
        for img_path in valid_images[1:]:
            img = Image.open(img_path).convert('RGB')
            other_images.append(img)
            
        # Save validation
        first_image.save(output_path, save_all=True, append_images=other_images)
        return f"Successfully created PDF: {output_path}"
    except Exception as e:
        return f"Error converting images: {e}"

def convert_docx_to_pdf(docx_path: str, output_folder: str = None):
    """
    Converts a DOCX file to PDF using docx2pdf.
    """
    if convert is None:
        return "Error: docx2pdf module not installed."
        
    if not os.path.isfile(docx_path):
        return f"Error: The file '{docx_path}' was not found."
        
    if not output_folder:
        output_folder = os.path.dirname(docx_path)
        
    output_filename = os.path.splitext(os.path.basename(docx_path))[0] + ".pdf"
    output_path = os.path.join(output_folder, output_filename)
    
    try:
        # docx2pdf converts to the same folder by default if only input is given, 
        # or we can specify output path
        convert(docx_path, output_path)
        return f"Successfully converted to PDF: {output_path}"
    except Exception as e:
        return f"Error converting DOCX: {e}"
