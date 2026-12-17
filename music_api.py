import httpx
from urllib.parse import quote


async def search_songs(query: str, limit: int = 5) -> list:
    """iTunes Search API — free, no key needed."""
    url = (
        f"https://itunes.apple.com/search?term={quote(query)}"
        f"&media=music&limit={limit}"
    )
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url)
        if r.status_code != 200:
            return []
        data = r.json()
        results = []
        for item in data.get("results", []):
            results.append({
                "title": item.get("trackName", "Unknown"),
                "artist": item.get("artistName", "Unknown"),
                "album": item.get("collectionName", ""),
                "preview": item.get("previewUrl"),
                "cover": item.get("artworkUrl100"),
                "link": item.get("trackViewUrl"),
                "duration_ms": item.get("trackTimeMillis", 0),
            })
        return results
