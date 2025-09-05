import os
import requests
from urllib.parse import urlparse
import uuid
import hashlib
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
}

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "video/mp4", "video/webm"}


def hash_content(content: bytes) -> str:
    """Generate a hash to detect duplicates."""
    return hashlib.md5(content).hexdigest()


def fetch_media(url, save_dir="Fetched_Media", seen_hashes=None):
    os.makedirs(save_dir, exist_ok=True)
    seen_hashes = seen_hashes or set()

    try:
        # Fetch page or direct file
        response = requests.get(url, timeout=15, headers=HEADERS)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").split(";")[0].strip()

        # If it's a webpage, try to extract media (image or video)
        if "text/html" in content_type:
            soup = BeautifulSoup(response.text, "html.parser")

            media_url = None

            # Try to get video
            meta_video = soup.find("meta", property="og:video")
            if meta_video and meta_video.get("content"):
                media_url = meta_video["content"]
                print(f"🎥 Found video URL: {media_url}")
            else:
                # fallback: get image
                meta_img = soup.find("meta", property="og:image")
                if meta_img and meta_img.get("content"):
                    media_url = meta_img["content"]
                    print(f"🖼️ Found image URL: {media_url}")

            if not media_url:
                raise ValueError("No media found on the page")

            # Download actual media
            response = requests.get(media_url, timeout=15, headers=HEADERS)
            response.raise_for_status()
            url = media_url
            content_type = response.headers.get("Content-Type", "").split(";")[0].strip()

        # ⚠️ Precaution: Only save allowed media types
        if content_type not in ALLOWED_TYPES:
            print(f"⚠️ Skipping {url} (untrusted type: {content_type})")
            return

        # Check content length (avoid suspiciously huge files)
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > 200 * 1024 * 1024:  # 200 MB cap
            print(f"⚠️ Skipping {url} (file too large: {content_length} bytes)")
            return

        # Duplicate prevention by hash
        content = response.content
        file_hash = hash_content(content)
        if file_hash in seen_hashes:
            print(f"⏭️ Skipped duplicate from {url}")
            return
        seen_hashes.add(file_hash)

        # Extract filename
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = f"media_{uuid.uuid4().hex}"

        file_path = os.path.join(save_dir, filename)

        # If file with same name already exists, generate unique name
        base, ext = os.path.splitext(file_path)
        counter = 1
        while os.path.exists(file_path):
            file_path = f"{base}_{counter}{ext}"
            counter += 1

        # Save file
        with open(file_path, "wb") as f:
            f.write(content)

        print(f"✅ Saved at: {file_path}")

    except Exception as e:
        print(f"❌ Failed to fetch media from {url}. Error: {e}")


def main():
    print("Enter multiple URLs (image or video). Type 'done' when finished:")
    urls = []
    while True:
        user_input = input("> ").strip()
        if user_input.lower() == "done":
            break
        if user_input:
            urls.append(user_input)

    if not urls:
        print("⚠️ No URLs provided.")
        return

    seen_hashes = set()
    for url in urls:
        fetch_media(url, seen_hashes=seen_hashes)


if __name__ == "__main__":
    main()
