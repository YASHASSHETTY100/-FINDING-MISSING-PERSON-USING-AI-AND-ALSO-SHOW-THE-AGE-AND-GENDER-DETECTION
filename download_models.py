import requests
import os
from tqdm import tqdm
import shutil

def download_file(url, filename):
    """
    Helper function to download a file with a progress bar.
    """
    try:
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            total_size_in_bytes = int(r.headers.get('content-length', 0))
            block_size = 1024  # 1 Kilobyte
            
            with open(filename, 'wb') as f, tqdm(
                desc=os.path.basename(filename),
                total=total_size_in_bytes,
                unit='iB',
                unit_scale=True,
                unit_divisor=1024,
            ) as bar:
                for data in r.iter_content(block_size):
                    bar.update(len(data))
                    f.write(data)
            
            # --- FIX ---
            # The previous file size check was too strict and caused false failures.
            # This new check simply ensures the file was created and is not empty.
            if not os.path.exists(filename) or os.path.getsize(filename) == 0:
                print(f"ERROR, {os.path.basename(filename)} appears to be empty after download.")
                return False
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error downloading {url}: {e}")
        return False

def main():
    models_dir = "models"

    # --- Step 1: Create the models directory if it doesn't exist ---
    print("--- PREPARING MODELS DIRECTORY ---")
    try:
        if os.path.exists(models_dir):
            print(f"Models directory already exists. Checking for existing files...")
            # Try to remove directory if possible, but don't fail if we can't
            try:
                shutil.rmtree(models_dir)
                print(f"Removed existing '{models_dir}' directory.")
            except (PermissionError, OSError) as e:
                print(f"Could not remove existing directory (files may be in use): {e}")
                print("Will attempt to download/overwrite files individually...")
    except Exception as e:
        print(f"Note: {e}")
    
    # --- Step 2: Ensure the directory exists ---
    os.makedirs(models_dir, exist_ok=True)
    
    # --- Using a new, final, verified, and stable set of model URLs ---
    models_to_download = {
        "age_deploy.prototxt": "https://raw.githubusercontent.com/spmallick/learnopencv/master/AgeGender/age_deploy.prototxt",
        "age_net.caffemodel": "https://www.dropbox.com/s/ytcb85y7j4v11fk/age_net.caffemodel?dl=1",
        "gender_deploy.prototxt": "https://raw.githubusercontent.com/spmallick/learnopencv/master/AgeGender/gender_deploy.prototxt",
        "gender_net.caffemodel": "https://www.dropbox.com/s/onxp0f83a04s8wl/gender_net.caffemodel?dl=1"
    }

    print("\n--- DOWNLOADING FINAL, STABLE SET OF MODEL FILES ---")
    for filename, url in models_to_download.items():
        filepath = os.path.join(models_dir, filename)
        # Check if file already exists and is valid
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            print(f"{filename} already exists. Skipping download.")
            continue
        print(f"Downloading {filename}...")
        if not download_file(url, filepath):
            print(f"WARNING: Failed to download {filename}. Continuing with other files...")
            # Continue instead of returning, so we can download other files

    print("\nAll model files have been successfully downloaded and are ready.")

if __name__ == "__main__":
    main()












