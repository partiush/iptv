import os
import re
import urllib.request

M3U_URL = os.environ.get("M3U_URL", "").strip()
SELECTED_FILE = "selected.txt"
OUTPUT_FILE = "playlist.m3u"
ALL_CHANNELS_FILE = "channels.txt"

req = urllib.request.Request(M3U_URL, headers={"User-Agent": "Mozilla/5.0"})
raw_text = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="ignore")

lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

entries = []
seen_names = set()
i = 0
while i < len(lines):
    if lines[i].startswith("#EXTINF"):
        extinf = lines[i]
        extra_tags = []
        i += 1
        while i < len(lines) and lines[i].startswith("#"):
            extra_tags.append(lines[i])
            i += 1
        if i < len(lines):
            url = lines[i]
            # Extract clean channel name after the last comma
            name = extinf.split(",")[-1].strip()
            name_key = name.lower()

            # Skip .mpd streams and duplicate channel names
            if ".mpd" not in url.lower() and name_key and name_key not in seen_names:
                seen_names.add(name_key)
                # Strip group-title so there are zero categories
                clean_extinf = re.sub(r'\s*group-title="[^"]*"', "", extinf)
                entries.append((name, clean_extinf, extra_tags, url))
    i += 1

# Save full list of available non-MPD channels for the Web UI picker
with open(ALL_CHANNELS_FILE, "w", encoding="utf-8") as f:
    for name, _, _, _ in sorted(entries, key=lambda x: x[0].lower()):
        f.write(name + "\n")

# Load your selected channels if selected.txt exists
selected_order = []
if os.path.exists(SELECTED_FILE):
    with open(SELECTED_FILE, "r", encoding="utf-8") as f:
        selected_order = [line.strip() for line in f if line.strip()]

entry_map = {name.lower(): (clean_extinf, extra_tags, url) for name, clean_extinf, extra_tags, url in entries}

# Build final flat M3U in your exact chosen order
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n")
    for sel in selected_order:
        item = entry_map.get(sel.lower())
        if item:
            clean_extinf, extra_tags, url = item
            f.write(clean_extinf + "\n")
            for tag in extra_tags:
                f.write(tag + "\n")
            f.write(url + "\n")
