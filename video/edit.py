"""Final cut: trims the two ReplayMod reel renders (cut points from shots.reel), adds captions and an original
synthesized soundtrack (music.py), exports 2560x1440 60 FPS H.264. Usage: python3 edit.py BRAIN_REEL.mp4 LINK_REEL.mp4 OUT.mp4"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
import shots

W, H, FPS = 2560, 1440, 60
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
# (reel, shot, start offset s, length s, caption, small label); CAP_AT: caption start (s into clip) where it must wait
# for the physical lamps (measured in the render: lamps change 2.9 s / 2.4 s into out4 / out8)
CAP_OUT = {"l_lands": 3.0}                    # caption end (s into clip): the lit region is then shown with no text
CAP_AT = {}                               # caption start (s into clip) for shots whose caption must wait
TOP = {"l_write"}
# Bloom on lit redstone lamps only (pixels with R > 150, G > 110, R - B > 90): a tight glow plus a wide halo, screen-blended
LAMP = "format=rgb24,geq=r='255*gt(r(X,Y),150)*gt(r(X,Y)-b(X,Y),90)*gt(g(X,Y),110)':g='210*gt(r(X,Y),150)*gt(r(X,Y)-b(X,Y),90)*gt(g(X,Y),110)':b='110*gt(r(X,Y),150)*gt(r(X,Y)-b(X,Y),90)*gt(g(X,Y),110)'"
BLOOM = set()                                          # bloom off: the user wants vanilla-looking light only
GLOW = (f"split=3[o][m1][m2];[m1]{LAMP},gblur=sigma=7,colorlevels=rimax=0.15:gimax=0.15:bimax=0.15[gc];"
        f"[m2]{LAMP},gblur=sigma=50,colorlevels=rimax=0.04:gimax=0.04:bimax=0.04[gh];[gc][gh]blend=all_mode=screen[gg];[o][gg]blend=all_mode=screen,format=yuv420p,")
                                      # caption at the top so the sign text stays readable
EDL = [
    ("brain", "hook", 0.0, 4.5, "I built a brain in Minecraft.", "Shaped from real human brain imaging data"),
    ("link", "l_approach", 0.0, 3.5, "And it responds to what you ask.", ""),
    ("link", "l_write", 0.3, 4.0, "Give it a question.", ""),
    ("link", "l_press", 0.0, 2.5, "Then press RUN.", ""),
    ("link", "l_proc", 0.0, 3.0, "Your words are converted into signals.", ""),
    ("link", "l_flyover", 1.0, 5.5, "Those signals pass through a neural network, where a physical neuron calculates the strength of one type of signal.", "49,164 blocks · physical redstone computation"),
    ("link", "l_lapse", 0.5, 3.5, "Its output feeds back into the network.", "Real redstone arithmetic · footage accelerated 21×"),
    ("link", "l_decide", 0.5, 8.8, "The network compares the signals from all eight brain regions. The strongest wins.", "Memory 3 · Judgment 7 · Vision 3"),
    ("link", "l_axon", 0.0, 5.0, "The winning signal travels along a physical redstone axon...", "Judgment → Prefrontal cortex"),
    ("link", "l_lands", 2.0, 6.0, "...and activates the corresponding cortex.", ""),
    ("link", "l_hero", 0.5, 5.0, "Redstone Cortex.", "A brain-inspired computer built in vanilla Minecraft"),
]


def caption(path, big, small, top=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if big or small:                                      # soft gradient (bottom, or top) for legibility
        for i in range(420):
            y = i if top else H - 1 - i
            d.line([(0, y), (W, y)], fill=(0, 0, 0, int(190 * (420 - i) / 420)))
    fb, fs = ImageFont.truetype(FONT, 96, index=1), ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 48)
    yb, ys = (200, 290) if top else (H - 200, H - 110)
    if big:
        def fill(lim):                                    # greedy word wrap at a pixel width limit
            out, cur = [], ""
            for x in big.split(" "):
                if cur and fb.getlength(f"{cur} {x}") > lim: out.append(cur); cur = x
                else: cur = f"{cur} {x}".strip()
            return out + [cur]
        lim = W - 240; lines = fill(lim)                  # fewest lines, then the narrowest width that keeps that count
        while lim > 200 and len(fill(lim - 20)) == len(lines): lim -= 20
        lines = fill(lim)
        for i, ln in enumerate(lines):
            d.text((W // 2, yb - 110 * (len(lines) - 1 - i)), ln, font=fb, fill="white", anchor="ms", stroke_width=4, stroke_fill=(0, 0, 0))
    if small: d.text((W // 2, ys), small, font=fs, fill=(235, 235, 235), anchor="ms", stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(path)


def main(brain_mp4, link_mp4, out):
    src = {"brain": brain_mp4, "link": link_mp4}
    reels = {r: dict((n, (a / 1000, b / 1000)) for n, a, b in shots.reel(shots.REELS[r])[1]) for r in src}
    tmp = tempfile.mkdtemp(); parts = []
    for i, (r, n, off, ln, big, small) in enumerate(EDL):
        s0, s1 = reels[r][n]; t = s0 + off + 0.02                 # skip the cut frame
        ln = min(ln, round(s1 - t, 3)); EDL[i] = EDL[i][:3] + (ln,) + EDL[i][4:]   # never run into the next shot
        png = f"{tmp}/c{i}.png"; caption(png, big, small, n in TOP); p = f"{tmp}/p{i}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-t", f"{ln}", "-i", src[r], "-loop", "1", "-t", f"{ln}", "-i", png,
                        "-filter_complex", f"[0:v]scale={W}:{H},fps={FPS},{GLOW if n in BLOOM else ''}setsar=1[v];[1:v]format=rgba,fade=in:st={CAP_AT.get(n, 0.3)}:d=0.4:alpha=1,"
                        f"fade=out:st={CAP_OUT.get(n, ln - 0.5)}:d=0.4:alpha=1[c];[v][c]overlay=0:0,format=yuv420p",
                        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16", p], check=True)
        parts.append(p)
    total = sum(e[3] for e in EDL)
    open(f"{tmp}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
    starts = [sum(e[3] for e in EDL[:i]) for i in range(len(EDL))]
    names = [e[1] for e in EDL]                                   # arpeggio enters with the demo, beat at the neuron
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([os.path.join(here, "../.venv/bin/python"), os.path.join(here, "music.py"), f"{total}", f"{tmp}/music.wav",
                    f"{starts[names.index('l_approach')]}", f"{starts[names.index('l_flyover')]}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                    "-i", f"{tmp}/music.wav",
                    "-filter_complex", f"[0:v]fade=in:st=0:d=0.6,fade=out:st={total - 1.2}:d=1.2[v];"
                    f"[1:a]afade=in:st=0:d=2,afade=out:st={total - 2}:d=2[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", str(FPS),
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, f"{total:.1f} s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
