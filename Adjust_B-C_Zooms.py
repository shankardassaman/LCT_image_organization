import os
import shutil
import subprocess
from pathlib import Path
import numpy as np

dest_base = r"Z:\users\amanshan"
FIJI_PATH = r"C:\Fiji.app\ImageJ-win64.exe"

# ===== RESUME SETTINGS =====
RESUME_FROM_SAMPLE = "Kahvecioglu_01_HK156_NuclearBlueDCS2-eGFP-tdTomato-CD8a"  # Change if needed
SKIP_BC_ADJUSTMENT = False  # Set to True if B/C already done
# ============================

def get_tiff_files(directory):
    tiff_extensions = {'.tif', '.tiff'}
    files = [f for f in os.listdir(directory) 
             if os.path.isfile(os.path.join(directory, f)) 
             and Path(f).suffix.lower() in tiff_extensions]
    return sorted(files)

def create_macro_brightness_contrast(input_file, output_file):
    input_file = input_file.replace("\\", "/")
    output_file = output_file.replace("\\", "/")

    macro = f"""
open("{input_file}");
print("Processing: {input_file}");
run("Enhance Contrast", "saturated=0.35");  // Auto contrast
save("{output_file}");
print("Saved: {output_file}");
close();
"""
    return macro


def create_macro_zoom(input_file, output_file, zoom_percentage):
    # Convert Windows paths to forward slashes for FIJI
    input_file = input_file.replace("\\", "/")
    output_file = output_file.replace("\\", "/")
    
    macro = f"""
open("{input_file}");
run("Set Zoom...", "zoom={zoom_percentage}");
save("{output_file}");
close();
"""
    return macro

def run_fiji_macro(macro_code, task_name=""):
    """Execute FIJI macro WITH detailed error output"""
    macro_file = r"temp_fiji_macro.ijm"
    
    with open(macro_file, 'w') as f:
        f.write(macro_code)
    
    try:
        result = subprocess.run(
            [FIJI_PATH, "--headless", "--console", "-macro", macro_file],
            capture_output=True,
            timeout=120,
            text=True
        )
        
        # Print all output for debugging
        if result.stdout:
            print(f"      FIJI: {result.stdout.strip()[:150]}")
        if result.stderr:
            print(f"      ERROR: {result.stderr.strip()[:150]}")
        if result.returncode != 0:
            print(f"      Return code: {result.returncode}")
            return False
        return True
            
    except subprocess.TimeoutExpired:
        print(f"      ⚠ FIJI timeout ({task_name})")
        return False
    except Exception as e:
        print(f"      ⚠ Error ({task_name}): {str(e)}")
        return False
    finally:
        if os.path.exists(macro_file):
            os.remove(macro_file)

if not os.path.exists(FIJI_PATH):
    print(f"⚠ FIJI not found at {FIJI_PATH}")
    exit(1)

sample_folders = sorted([f for f in os.listdir(dest_base) 
                  if os.path.isdir(os.path.join(dest_base, f)) and f.startswith("Kahvecioglu")])

# Find resume point
resume_idx = 0
if RESUME_FROM_SAMPLE in sample_folders:
    resume_idx = sample_folders.index(RESUME_FROM_SAMPLE)
    sample_folders = sample_folders[resume_idx:]

print(f"Found {len(sample_folders)} sample folder(s)")
print(f"Starting from: {sample_folders[0]}\n")

for sample_folder in sample_folders:
    sample_path = os.path.join(dest_base, sample_folder)
    print(f"Processing: {sample_folder}")
    
    channel_folders = sorted([f for f in os.listdir(sample_path) 
                       if os.path.isdir(os.path.join(sample_path, f))])
    
    for channel_folder in channel_folders:
        channel_path = os.path.join(sample_path, channel_folder)
        tiff_files = get_tiff_files(channel_path)
        
        if not tiff_files:
            print(f"  ⚠ {channel_folder}: No TIFF files")
            continue
        
        print(f"  {channel_folder}: {len(tiff_files)} images")
        
        # ===== STEP 1: Brightness/Contrast =====
        if not SKIP_BC_ADJUSTMENT:
            print(f"    Adjusting brightness/contrast...")
            for tiff_file in tiff_files:
                file_path = os.path.join(channel_path, tiff_file)
                macro = create_macro_brightness_contrast(file_path, file_path)
                success = run_fiji_macro(macro, f"BC: {tiff_file}")
                if success:
                    print(f"      ✓ {tiff_file}")
                else:
                    print(f"      ✗ {tiff_file} FAILED")
        
        # ===== STEP 2: Create Zoom Folders =====
        if len(tiff_files) >= 4:
            middle_idx = len(tiff_files) // 2
            start_idx = max(0, middle_idx - 2)
            end_idx = min(len(tiff_files), middle_idx + 2)
            middle_four = tiff_files[start_idx:end_idx]
            
            # 50% zoom
            zoomed_folder_50 = os.path.join(sample_path, f"{channel_folder}_zoomed_50pct")
            os.makedirs(zoomed_folder_50, exist_ok=True)
            
            print(f"    Creating 50% zoom folder...")
            for tiff_file in middle_four:
                try:
                    src_file = os.path.join(channel_path, tiff_file)
                    dest_file = os.path.join(zoomed_folder_50, tiff_file)
                    shutil.copy2(src_file, dest_file)
                    
                    zoomed_filename = Path(tiff_file).stem + "_50pct_zoomed" + Path(tiff_file).suffix
                    zoomed_path = os.path.join(zoomed_folder_50, zoomed_filename)
                    
                    macro = create_macro_zoom(dest_file, zoomed_path, 50)
                    success = run_fiji_macro(macro, f"50%: {zoomed_filename}")
                    if success:
                        print(f"      ✓ {zoomed_filename}")
                except Exception as e:
                    print(f"      ✗ Error copying {tiff_file}: {str(e)}")
            
            # 100% zoom
            zoomed_folder_100 = os.path.join(sample_path, f"{channel_folder}_zoomed_100pct")
            os.makedirs(zoomed_folder_100, exist_ok=True)
            
            print(f"    Creating 100% zoom folder...")
            for tiff_file in middle_four:
                try:
                    src_file = os.path.join(channel_path, tiff_file)
                    dest_file = os.path.join(zoomed_folder_100, tiff_file)
                    shutil.copy2(src_file, dest_file)
                    
                    zoomed_filename = Path(tiff_file).stem + "_100pct_zoomed" + Path(tiff_file).suffix
                    zoomed_path = os.path.join(zoomed_folder_100, zoomed_filename)
                    
                    macro = create_macro_zoom(dest_file, zoomed_path, 100)
                    success = run_fiji_macro(macro, f"100%: {zoomed_filename}")
                    if success:
                        print(f"      ✓ {zoomed_filename}")
                except Exception as e:
                    print(f"      ✗ Error copying {tiff_file}: {str(e)}")

print("\n✓ Processing complete!")