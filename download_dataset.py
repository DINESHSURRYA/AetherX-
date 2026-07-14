import kagglehub
import shutil
import os
import time

def download_with_retry(max_retries=3):
    for attempt in range(max_retries):
        try:
            print(f"Downloading dataset... (Attempt {attempt+1}/{max_retries})")
            path = kagglehub.dataset_download("adwaittagalpallewar/medical-document-ocr-text-dataset")
            print(f"Downloaded to {path}")
            return path
        except Exception as e:
            print(f"Attempt {attempt+1} failed with error: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
            else:
                raise e

path = download_with_retry()

target_dir = os.path.join(os.path.dirname(__file__), "dataset")
if os.path.exists(target_dir):
    shutil.rmtree(target_dir)

print(f"Moving to {target_dir}...")
shutil.copytree(path, target_dir)
print("Dataset downloaded and moved successfully!")
