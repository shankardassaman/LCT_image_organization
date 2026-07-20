import os
import shutil
from pathlib import Path
import numpy as np

# Define source and destination directories
source_base = r"Z:\users\hanali\LifeCanvas_Data\HanKahvecioglu_032326_BU"
dest_base = r"Z:\users\amanshan"

# ===== RESUME FROM FOLDER 14 =====
SKIP_FIRST_N_FOLDERS = 13  # Skip first 13, start at 14th
# ===================================

def get_image_extensions():
    """Common image file extensions"""
    return {'.tif', '.tiff', '.png', '.jpg', '.jpeg', '.bmp', '.lsm', '.czi'}

def is_image_file(filename):
    """Check if file is an image based on extension"""
    return Path(filename).suffix.lower() in get_image_extensions()

# Get all sample folders starting with "Kahvecioglu"
sample_folders = [f for f in os.listdir(source_base) 
                  if os.path.isdir(os.path.join(source_base, f)) and f.startswith("Kahvecioglu")]

# Sort for consistency
sample_folders.sort()

# Skip the first N folders
sample_folders = sample_folders[SKIP_FIRST_N_FOLDERS:]

print(f"Resuming from folder {SKIP_FIRST_N_FOLDERS + 1}")
print(f"Remaining folders to process: {len(sample_folders)}\n")

print(f"Found {len(sample_folders)} sample folder(s)\n")

for sample_folder in sample_folders:
    sample_path = os.path.join(source_base, sample_folder)
    
    # Create corresponding destination sample folder
    dest_sample_path = os.path.join(dest_base, sample_folder)
    os.makedirs(dest_sample_path, exist_ok=True)
    print(f"Processing: {sample_folder}")
    
    # Get all channel folders within this sample
    channel_folders = [f for f in os.listdir(sample_path) 
                       if os.path.isdir(os.path.join(sample_path, f))]
    
    for channel_folder in channel_folders:
        channel_path = os.path.join(sample_path, channel_folder)
        dest_channel_path = os.path.join(dest_sample_path, channel_folder)
        
        # Create destination channel folder
        os.makedirs(dest_channel_path, exist_ok=True)
        
        # Get all image files in this channel folder
        image_files = [f for f in os.listdir(channel_path) 
                      if os.path.isfile(os.path.join(channel_path, f)) and is_image_file(f)]
        
        # Sort to ensure consistent ordering
        image_files.sort()
        
        total_images = len(image_files)
        
        if total_images == 0:
            print(f"  ⚠ {channel_folder}: No images found")
            continue
        
        # Calculate 25% to 75% range
        start_idx = int(total_images * 0.25)
        end_idx = int(total_images * 0.75)
        
        # Get subset of images in the 25-75% range
        subset_images = image_files[start_idx:end_idx]
        
        # Select 10 equally spaced images from the subset
        if len(subset_images) >= 10:
            indices = np.linspace(0, len(subset_images) - 1, 10, dtype=int)
            selected_images = [subset_images[i] for i in indices]
        else:
            selected_images = subset_images
            print(f"  ⚠ {channel_folder}: Only {len(subset_images)} images in 25-75% range (copied all)")
        
        # Copy selected images
        for image_file in selected_images:
            src_file = os.path.join(channel_path, image_file)
            dest_file = os.path.join(dest_channel_path, image_file)
            shutil.copy2(src_file, dest_file)
        
        print(f"  ✓ {channel_folder}: Copied {len(selected_images)} images")

print("\n✓ Image copying complete!")