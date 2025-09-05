# 🖼️🎥 Multi-URL Media Downloader

A Python script that downloads **images and videos** from direct links or webpage URLs (e.g., Pexels photo/video pages).  
It supports multiple URLs, avoids duplicates, and includes safety precautions when downloading from unknown sources.  

---

## 🚀 Features
- ✅ Handles **multiple URLs** at once (paste one per line).  
- ✅ Works with **direct file links** or **page URLs** (extracts `og:image` or `og:video`).  
- ✅ **Precautions for safety**:  
  - Only allows trusted file types (`jpeg`, `png`, `webp`, `mp4`, `webm`).  
  - Skips files larger than **200 MB**.  
  - Timeout and error handling for failed connections.  
- ✅ **Duplicate prevention**:  
  - Uses file hash to detect duplicates.  
  - Prevents overwriting by renaming files (`file_1.jpg`, `file_2.jpg`, etc.).  
- ✅ **HTTP header checks**:  
  - `Content-Type` → ensures file type is safe.  
  - `Content-Length` → skips suspiciously large files.  
  - Status code handling (`4xx`, `5xx` errors).  

---

## 📦 Requirements
- Python 3.8+  
- Libraries:  
  ```bash
  pip install requests beautifulsoup4
