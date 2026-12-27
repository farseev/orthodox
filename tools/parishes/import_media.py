#!/usr/bin/env python3
"""Bring chosen photos and videos of a parish into the site:  python3 tools/parishes/import_media.py picks.json <download dir>

picks.json: {slug: {"dir": sub-folder, "source": host in permissions.json, "photos": [file | {"f": file, "crop": [l,t,r,b] as fractions,
"nohero": 1, "pos": css}], "walk": [1-based photo numbers for the moving hero], "clips": [[file, [[start, end], ...], width]], "after_commons": 1}}
Writes parish/media/<slug>/NN.webp (1600 px), NN-s.webp (720 px), og.jpg (1200x630), walk.mp4/.jpg, clip-N.mp4/.jpg and updates photos.json.
Before choosing a photo: it must show this parish, and no child's face may be visible, even in the background.
Metadata (place, camera, time) is removed; colours are converted to sRGB.
"""
import io, json, os, subprocess, sys
from PIL import Image, ImageCms, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRGB = ImageCms.createProfile("sRGB")


def load(p, crop=None):
    im = ImageOps.exif_transpose(Image.open(p))
    icc = im.info.get("icc_profile")
    if icc and im.mode in ("RGB", "RGBA"):
        try:
            im = ImageCms.profileToProfile(im.convert("RGB"), ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB)
        except ImageCms.PyCMSError:
            pass
    im = im.convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(w * crop[0]), int(h * crop[1]), int(w * crop[2]), int(h * crop[3])))
    out = Image.new("RGB", im.size)   # drops every kind of metadata
    out.paste(im)
    return out


def main(picks, src):
    P = json.load(open(picks, encoding="utf-8"))
    pf = os.path.join(HERE, "photos.json")
    DB = json.load(open(pf, encoding="utf-8")) if os.path.exists(pf) else {}
    for slug, c in P.items():
        d = os.path.join(ROOT, "parish", "media", slug)
        os.makedirs(d, exist_ok=True)
        rec = {"source": c.get("source", ""), "photos": [], "videos": []}
        if c.get("after_commons"):
            rec["after_commons"] = 1
        ims = []
        for n, x in enumerate(c["photos"], 1):
            x = x if isinstance(x, dict) else {"f": x}
            im = load(os.path.join(src, c["dir"], x["f"]), x.get("crop"))
            big, small = im.copy(), im.copy()
            big.thumbnail((1600, 1600), Image.LANCZOS)
            small.thumbnail((720, 960), Image.LANCZOS)
            a, b = "%02d.webp" % n, "%02d-s.webp" % n
            big.save(os.path.join(d, a), quality=80, method=6)
            small.save(os.path.join(d, b), quality=76, method=6)
            e = {"f": a, "t": b, "w": big.width, "h": big.height}
            e.update({k: x[k] for k in ("nohero", "pos") if k in x})
            rec["photos"].append(e)
            ims.append(big)
        if c["photos"] and not c.get("after_commons"):
            ImageOps.fit(ims[0], (1200, 630), Image.LANCZOS, centering=(.5, .45)).save(os.path.join(d, "og.jpg"), quality=84, progressive=True)
            rec["og"] = "og.jpg"
        if c.get("walk"):
            tmp = []
            for k in c["walk"]:
                t = os.path.join(d, "_%d.jpg" % k)
                ims[k - 1].save(t, quality=95)
                tmp.append(t)
            subprocess.run([sys.executable, os.path.join(HERE, "walk.py"), os.path.join(d, "walk.mp4")] + tmp, check=True)
            for t in tmp:
                os.remove(t)
            rec["videos"].append({"f": "walk.mp4", "p": "walk.jpg", "w": 1280, "h": 720, "bg": 1, "loop": 1})
        for n, (f, parts, width) in enumerate(c.get("clips", []), 1):
            out = os.path.join(d, "clip-%d.mp4" % n)
            fl = "".join("[0:v]trim=%s:%s,setpts=PTS-STARTPTS,scale=%d:-2,format=yuv420p[v%d];[0:a]atrim=%s:%s,asetpts=PTS-STARTPTS[a%d];" % (a, b, width, i, a, b, i) for i, (a, b) in enumerate(parts))
            fl += "".join("[v%d][a%d]" % (i, i) for i in range(len(parts))) + "concat=n=%d:v=1:a=1[v][a]" % len(parts)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(src, c["dir"], f), "-filter_complex", fl, "-map", "[v]", "-map", "[a]", "-map_metadata", "-1",
                            "-c:v", "libx264", "-crf", "25", "-preset", "medium", "-r", "30", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", out, "-frames:v", "1", "-q:v", "4", out[:-4] + ".jpg"], check=True)
            w, h = Image.open(out[:-4] + ".jpg").size
            rec["videos"].append({"f": "clip-%d.mp4" % n, "p": "clip-%d.jpg" % n, "w": w, "h": h})
        DB[slug] = rec
        print(slug, len(rec["photos"]), "photos", len(rec["videos"]), "videos")
    json.dump(DB, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
