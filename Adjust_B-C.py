import os
import subprocess
from pathlib import Path

dest_base = r"Z:\users\amanshan"
FIJI_PATH = r"C:\Fiji.app\ImageJ-win64.exe"

# ===== RESUME SETTINGS =====
RESUME_FROM_SAMPLE = "Kahvecioglu_02_HK159_NuclearBlueDCS2-eGFP-tdTomato-Ly6G"
SKIP_BC_ADJUSTMENT = False
# ============================

def get_tiff_files(directory):
    tiff_extensions = {'.tif', '.tiff'}
    return sorted([
        f for f in os.listdir(directory)
        if os.path.isfile(os.path.join(directory, f))
        and Path(f).suffix.lower() in tiff_extensions
    ])

def create_macro_brightness_contrast(input_file):
    input_file = input_file.replace("\\", "/")
    macro = f"""
open("{input_file}");
print("Processing: {input_file}");
run("Enhance Contrast", "saturated=0.35");
save("{input_file}");
print("Saved: {input_file}");
close();
"""
    return macro

def run_fiji_macro(macro_code, task_name=""):
    macro_file = "temp_fiji_macro.ijm"
    with open(macro_file, 'w') as f:
        f.write(macro_code)

    try:
        result = subprocess.run(
            [FIJI_PATH, "--headless", "--console", "-macro", macro_file],
            capture_output=True,
            timeout=120,
            text=True
        )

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

sample_folders = sorted([
    f for f in os.listdir(dest_base)
    if os.path.isdir(os.path.join(dest_base, f)) and f.startswith("Kahvecioglu")
])

# Resume logic
if RESUME_FROM_SAMPLE in sample_folders:
    start_idx = sample_folders.index(RESUME_FROM_SAMPLE)
    sample_folders = sample_folders[start_idx:]

print(f"Found {len(sample_folders)} sample folder(s)")
print(f"Starting from: {sample_folders[0]}\n")

for sample_folder in sample_folders:
    sample_path = os.path.join(dest_base, sample_folder)
    print(f"Processing: {sample_folder}")

    channel_folders = sorted([
        f for f in os.listdir(sample_path)
        if os.path.isdir(os.path.join(sample_path, f))
    ])

    for channel_folder in channel_folders:
        channel_path = os.path.join(sample_path, channel_folder)
        tiff_files = get_tiff_files(channel_path)

        if not tiff_files:
            print(f"  ⚠ {channel_folder}: No TIFF files")
            continue

        print(f"  {channel_folder}: {len(tiff_files)} images")

        if not SKIP_BC_ADJUSTMENT:
            print(f"    Adjusting brightness/contrast...")
            for tiff_file in tiff_files:
                file_path = os.path.join(channel_path, tiff_file)
                macro = create_macro_brightness_contrast(file_path)
                success = run_fiji_macro(macro, f"BC: {tiff_file}")
                print(f"      {'✓' if success else '✗'} {tiff_file}")

print("\n✓ Processing complete!")
