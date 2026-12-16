import hashlib, json, os, re, subprocess, sys, time
import xml.etree.ElementTree as ET
import requests

E = os.environ.get
REPO = E("GITHUB_REPOSITORY")
GH = f"https://api.github.com/repos/{REPO}"
GHH = {"Authorization": f"Bearer {E('GITHUB_TOKEN')}", "Accept": "application/vnd.github+json"}
IG = "https://graph.instagram.com/v26.0"

BRAND = {
    "instagram": dict(voice="hi-IN-SwaraNeural", rate="+12%", c0="0x7b2ff7", c1="0xf107a3", size=88, margin=620,
                      style="AI trends and creative AI tools. Punchy, visual, 20-30 seconds, 5-6 very short scenes."),
    "youtube": dict(voice="hi-IN-MadhurNeural", rate="+5%", c0="0x0f2027", c1="0x2c5364", size=68, margin=420,
                    style="Tutorial on a useful AI tool, website or automation. Clear numbered steps, 35-55 seconds, 6-8 scenes."),
}

def call(method, url, **kw):
    r = requests.request(method, url, timeout=300, **kw)
    if not r.ok:  # never echo the URL or headers, they may hold secrets
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:600]}")
    return r

def issues(state="all", labels=None):
    r = call("GET", f"{GH}/issues", headers=GHH, params={"state": state, "per_page": 100, "direction": "desc", "labels": labels})
    return [i for i in r.json() if i["user"]["login"] == "github-actions[bot]"]

def headlines():
    out = []
    try:
        hits = call("GET", "https://hn.algolia.com/api/v1/search_by_date",
                    params={"query": "AI", "tags": "story", "numericFilters": "points>30", "hitsPerPage": 15}).json()["hits"]
        out += [f"{h['title']} | {h.get('url', '')}" for h in hits]
    except Exception as e:
        print("HN failed", e)
    try:
        x = call("GET", "https://news.google.com/rss/search?q=new+AI+tool+when:3d&hl=en-IN&gl=IN&ceid=IN:en").text
        out += [f"{i.findtext('title')} | {i.findtext('link')}" for i in ET.fromstring(x).findall(".//item")[:15]]
    except Exception as e:
        print("News failed", e)
    if not out:
        raise RuntimeError("No research sources reachable")
    return "\n".join(out)

def write_scripts():
    used = "; ".join(i["title"] for i in issues()[:40])
    prompt = f"""You write original short videos in Hinglish. Pick ONE topic from these headlines.
{headlines()}
Do not repeat: {used}
Use only facts supported by the headline. Never invent features, prices, steps or URLs.
If unsure, tell viewers to check the official site.
Instagram style: {BRAND['instagram']['style']}
YouTube style: {BRAND['youtube']['style']}
Return JSON: {{"topic":str,"sources":[str],
"instagram":{{"title":str,"description":str,"hashtags":[str],"scenes":[S]}},
"youtube":{{"title":str(max 90 chars),"description":str,"hashtags":[str],"tags":[str],"scenes":[S]}}}}
S = {{"voice":"narration in Devanagari Hindi (English tool names allowed)",
"caption":"same words in Roman Hinglish","headline":"max 4 words",
"search":"2-3 English words for stock video"}}
The first scene is a strong hook; the last has a natural CTA."""
    model = E("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    r = call("POST", f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
             headers={"x-goog-api-key": E("GEMINI_API_KEY")},
             json={"contents": [{"parts": [{"text": prompt}]}],
                   "generationConfig": {"responseMimeType": "application/json"}})
    return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])

def run(*a):
    subprocess.run(a, check=True)

def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))

def stock(query, path):
    if not E("PEXELS_API_KEY"):
        return False
    try:
        vids = call("GET", "https://api.pexels.com/videos/search", headers={"Authorization": E("PEXELS_API_KEY")},
                    params={"query": query, "orientation": "portrait", "per_page": 3}).json()["videos"]
        f = min((f for f in vids[0]["video_files"] if (f.get("height") or 0) >= 1280), key=lambda f: f["height"])
        open(path, "wb").write(call("GET", f["link"]).content)
        return True
    except Exception as e:
        print("Stock fallback:", e)
        return False

def stamp(t):
    return f"0:{int(t // 60):02}:{t % 60:05.2f}"

def subtitles(path, scene, dur, b, header):
    clean = lambda s: re.sub(r"[{}\\\n]", " ", str(s))
    words = clean(scene["caption"]).split()
    chunks = [" ".join(words[i:i + 4]) for i in range(0, len(words), 4)]
    ass = f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: Cap,Noto Sans,{b['size']},&H00FFFFFF,&H00000000,&H00000000,1,1,6,2,2,80,140,{b['margin']}
Style: Head,Noto Sans,96,&H0000F6FF,&H00000000,&H00000000,1,1,7,2,8,80,80,300
[Events]
Format: Layer,Start,End,Style,Text
Dialogue: 0,{stamp(0)},{stamp(dur)},Head,{header}{clean(scene['headline'])}
"""
    total, t = sum(map(len, chunks)) or 1, 0
    for c in chunks:  # timing is proportional to text length (approximate)
        end = t + dur * len(c) / total
        ass += f"Dialogue: 0,{stamp(t)},{stamp(end)},Cap,{c}\n"
        t = end
    open(path, "w", encoding="utf-8").write(ass)

def render(platform, scenes):
    b, parts = BRAND[platform], []
    for n, s in enumerate(scenes):
        k = f"{platform}{n}"
        run("edge-tts", "--voice", b["voice"], f"--rate={b['rate']}", "--text", s["voice"], "--write-media", f"{k}.mp3")
        dur = seconds(f"{k}.mp3") + 0.2
        header = f"Step {n}: " if platform == "youtube" and 0 < n < len(scenes) - 1 else ""
        subtitles(f"{k}.ass", s, dur, b, header)
        if stock(s["search"], f"{k}bg.mp4"):
            src, dim = ["-stream_loop", "-1", "-i", f"{k}bg.mp4"], "eq=brightness=-0.2,"
        else:
            src = ["-f", "lavfi", "-i", f"gradients=s=1080x1920:c0={b['c0']}:c1={b['c1']}:speed=0.03:r=30"]
            dim = ""
        vf = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,{dim}ass={k}.ass"
        run("ffmpeg", "-y", "-loglevel", "error", *src, "-i", f"{k}.mp3", "-map", "0:v", "-map", "1:a",
            "-vf", vf, "-af", "apad", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", f"{k}.mp4")
        parts.append(f"file '{k}.mp4'")
    open("list.txt", "w").write("\n".join(parts))
    out = f"{platform}.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", "list.txt", "-c:v", "copy",
        "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-ar", "48000", "-movflags", "+faststart", out)
    return out

def host(path):
    ts = int(time.time())
    sig = hashlib.sha1(f"timestamp={ts}{E('CLOUDINARY_SECRET')}".encode()).hexdigest()
    with open(path, "rb") as f:
        return call("POST", f"https://api.cloudinary.com/v1_1/{E('CLOUDINARY_NAME')}/video/upload",
                    data={"api_key": E("CLOUDINARY_KEY"), "timestamp": ts, "signature": sig},
                    files={"file": f}).json()["secure_url"]

def make():
    d = write_scripts()
    requests.post(f"{GH}/labels", headers=GHH, json={"name": "approved", "color": "0e8a16"}, timeout=30)
    for p in BRAND:
        v = d[p]
        path = render(p, v["scenes"])
        meta = dict(url=host(path), title=v["title"][:95], description=v["description"],
                    hashtags=v["hashtags"][:8], tags=v.get("tags", [])[:10])
        script = "\n".join(f"{i + 1}. {s['caption']}" for i, s in enumerate(v["scenes"]))
        body = (f"**Preview:** {meta['url']}\n\n**Title:** {meta['title']}\n\n{meta['description']}\n\n"
                f"{' '.join(meta['hashtags'])}\n\n### Script\n{script}\n\n### Verify these sources\n"
                + "\n".join(d["sources"]) + f"\n\nLength: {seconds(path):.0f}s. Add label `approved` to publish.\n\n"
                f"<!--DATA\n{json.dumps(meta).replace('>', chr(92) + 'u003e')}\nDATA-->")
        call("POST", f"{GH}/issues", headers=GHH, json={"title": f"[{p}] {d['topic']}", "body": body, "labels": [p]})

def post_instagram(m):
    h = {"Authorization": f"Bearer {E('IG_TOKEN')}"}
    caption = f"{m['title']}\n\n{m['description']}\n\n{' '.join(m['hashtags'])}"[:2200]
    cid = call("POST", f"{IG}/{E('IG_USER_ID')}/media", headers=h,
               data={"media_type": "REELS", "video_url": m["url"], "caption": caption}).json()["id"]
    for _ in range(30):
        state = call("GET", f"{IG}/{cid}", headers=h, params={"fields": "status_code"}).json()["status_code"]
        if state == "FINISHED":
            break
        if state == "ERROR":
            raise RuntimeError("Instagram rejected the video")
        time.sleep(20)
    mid = call("POST", f"{IG}/{E('IG_USER_ID')}/media_publish", headers=h, data={"creation_id": cid}).json()["id"]
    try:
        return call("GET", f"{IG}/{mid}", headers=h, params={"fields": "permalink"}).json()["permalink"]
    except Exception:
        return f"published, media id {mid}"

def post_youtube(m):
    token = call("POST", "https://oauth2.googleapis.com/token", data={
        "client_id": E("YT_CLIENT_ID"), "client_secret": E("YT_CLIENT_SECRET"),
        "refresh_token": E("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}).json()["access_token"]
    video = call("GET", m["url"]).content
    start = call("POST", "https://www.googleapis.com/upload/youtube/v3/videos",
                 params={"uploadType": "resumable", "part": "snippet,status"},
                 headers={"Authorization": f"Bearer {token}", "X-Upload-Content-Type": "video/mp4"},
                 json={"snippet": {"title": m["title"], "categoryId": "28", "tags": m["tags"],
                                   "description": f"{m['description']}\n\n{' '.join(m['hashtags'])}"},
                       "status": {"privacyStatus": E("YT_PRIVACY") or "private",
                                  "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}})
    r = call("PUT", start.headers["Location"], headers={"Content-Type": "video/mp4"}, data=video)
    return f"https://youtu.be/{r.json()['id']}"

def publish():
    ready = {"instagram": E("IG_TOKEN"), "youtube": E("YT_REFRESH_TOKEN")}
    for p, post in (("instagram", post_instagram), ("youtube", post_youtube)):
        queue = issues("open", f"{p},approved")
        if not ready[p] or not queue:
            print(p, "nothing to do")
            continue
        i = queue[-1]  # oldest approved
        url = f"{GH}/issues/{i['number']}"
        # lock first so a crash cannot cause a double post
        call("PATCH", url, headers=GHH, json={"labels": [p, "publishing"]})
        try:
            meta = json.loads(re.search(r"<!--DATA\s*(\{.*\})\s*DATA-->", i["body"], re.S)[1])
            link = post(meta)
            call("POST", f"{url}/comments", headers=GHH, json={"body": f"Published: {link}"})
            call("PATCH", url, headers=GHH, json={"labels": [p, "published"], "state": "closed"})
        except Exception as e:
            call("PATCH", url, headers=GHH, json={"labels": [p, "failed"]})
            call("POST", f"{url}/comments", headers=GHH,
                 json={"body": f"FAILED: {str(e)[:800]}\n\nCheck the account before approving again."})

if __name__ == "__main__":
    {"make": make, "publish": publish}[sys.argv[1]]()
