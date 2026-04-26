import requests
import os
from concurrent.futures import ThreadPoolExecutor

PEXELS_API_KEY = "zXCPoRseVdlYn0EGogpmD5fhhHBzhflQQtf1B0PNwO2NFnKj0SKTOVuV"

cache = {}

def search_video(query):
    if query is None:
        return None

    if query in cache:
        return cache[query]

    url = "https://api.pexels.com/videos/search"

    try:
        response = requests.get(
            url,
            headers={"Authorization": PEXELS_API_KEY},
            params={"query": query, "per_page": 5},
            timeout=10
        )

        if response.status_code != 200:
            print("API error:", response.status_code)
            return None

        data = response.json()

        if not data.get("videos"):
            print("No videos for:", query)

            if query != "people working":
                return search_video("people working")

            return None

        video = data["videos"][0]

        # 🔥 smaller resolution
        video_url = None
        for f in video["video_files"]:
            if f["height"] <= 480:
                video_url = f["link"]
                break

        if video_url is None:
            video_url = video["video_files"][0]["link"]

        os.makedirs("temp", exist_ok=True)
        filename = f"temp/{query.replace(' ', '_')}.mp4"

        print("Downloading:", query)

        res = requests.get(video_url, timeout=10)

        with open(filename, "wb") as f:
            f.write(res.content)

        cache[query] = filename
        return filename

    except Exception as e:
        print("Download failed:", e)
        return None


# 🔥 PARALLEL DOWNLOADS
def download_videos_parallel(queries):
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(search_video, queries))
    return results