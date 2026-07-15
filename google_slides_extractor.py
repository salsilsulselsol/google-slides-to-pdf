#!/usr/bin/env python3
"""Ekstrak slide Google Slides (embed) yang tak bisa didownload ke PDF via screenshot.

Cara pakai:
  python google_slides_extractor.py <URL_EMBED> [output.pdf] [--width 1280] [--height 720] [--max-slides 200] [--wait 1500]

Contoh:
  python google_slides_extractor.py "https://docs.google.com/presentation/d/e/.../pubembed?start=false&loop=false&delayms=3000&slide=id.p3" output.pdf

Instalasi:
  pip install playwright Pillow
  playwright install chromium
"""
import sys, re, time, os, glob, argparse, io

def _need():
    miss = [m for m in ("playwright", "Pillow") if _miss(m)]
    if miss:
        print("❌ Belum terinstal: " + ", ".join(f"pip install {m}" for m in miss))
        print("   playwright install chromium")
        sys.exit(1)

def _miss(m):
    try:
        __import__(m)
        return False
    except ImportError:
        return True

def parse_url(u):
    u = re.sub(r'[&?]slide=id\.[^&]*', '', u)
    if '/pub?' in u and '/pubembed' not in u:
        u = u.replace('/pub?', '/pubembed?')
    if '?' not in u:
        return u + '?start=false&loop=false&delayms=9999'
    for k, v in (('start=', 'start=false'), ('loop=', 'loop=false'), ('delayms=', 'delayms=9999')):
        if k not in u:
            u += '&' + v
    return u

def _go_next(page):
    for s in ('[aria-label="Next slide"]', '[aria-label="Slide berikutnya"]',
              '.punch-viewer-nav-arrow-next', '.nav-arrow-next',
              'button[data-nav="next"]', '#navRight', '.punch-filmstrip-next-btn'):
        try:
            b = page.query_selector(s)
            if b and b.is_visible():
                b.click()
                return True
        except Exception:
            pass
    for fn in (lambda: page.keyboard.press('ArrowRight'),
               lambda: (page.mouse.click(640, 360), time.sleep(0.2), page.keyboard.press('ArrowRight'))):
        try:
            fn()
            return True
        except Exception:
            pass
    return False

def extract(url, out, w=1280, h=720, max_s=200, wait=1500):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    base = parse_url(url)
    print(f"🔗 {base}\n📐 {w}x{h}")
    shots, prev, same, n = [], None, 0, 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage'])
        pg = b.new_context(viewport={'width': w + 40, 'height': h + 100}, device_scale_factor=2).new_page()
        pg.goto(base, wait_until='networkidle', timeout=30000)
        time.sleep(2)
        while n < max_s:
            n += 1
            time.sleep(wait / 1000)
            ss = pg.screenshot()
            if ss == prev:
                same += 1
                if same >= 2:
                    print(f"\n✅ Slide terakhir di {n - same}")
                    break
            else:
                same, prev = 0, ss
                shots.append(ss)
                print(f"  📸 {n}", end='\r', flush=True)
            if not _go_next(pg):
                print(f"\n⚠️ Gagal navigasi di slide {n}")
                break
        b.close()
    if not shots:
        print("❌ Tidak ada slide yang diambil!")
        return 0
    print(f"\n📄 {len(shots)} slide. Menggabungkan...")
    imgs = []
    for i, s in enumerate(shots):
        im = Image.open(io.BytesIO(s)).convert('RGB')
        W, H = im.size
        imgs.append(im.crop((0, 0, W, H - 60)))
        print(f"  🖼️ {i + 1}/{len(shots)}", end='\r')
    print()
    imgs[0].save(out, save_all=True, append_images=imgs[1:], format='PDF', resolution=150)
    print(f"\n✅ {out} ({os.path.getsize(out) / 1048576:.1f} MB, {len(shots)} halaman)")
    return len(shots)

def main():
    ap = argparse.ArgumentParser(description='Ekstrak Google Slides embed ke PDF')
    ap.add_argument('url', help='URL embed Google Presentation')
    ap.add_argument('output', nargs='?', default=None, help='File PDF output (auto: outputN.pdf)')
    ap.add_argument('--width', type=int, default=1280, help='Lebar (default 1280)')
    ap.add_argument('--height', type=int, default=720, help='Tinggi (default 720)')
    ap.add_argument('--max-slides', type=int, default=200, help='Maksimal slide (default 200)')
    ap.add_argument('--wait', type=int, default=1500, help='Tunggu/ms per slide (default 1500)')
    a = ap.parse_args()
    if a.output is None:
        nums = [int(re.match(r"output(\d+)\.pdf", f).group(1)) for f in glob.glob("output*.pdf")]
        a.output = f"output{(max(nums) + 1 if nums else 1)}.pdf"
        print(f"📁 Output: {a.output}")
    _need()
    print("=" * 55 + "\n  Google Slides Embed Extractor\n" + "=" * 55)
    if extract(a.url, a.output, a.width, a.height, a.max_slides, a.wait) == 0:
        print("\n💡 Tips: URL valid & publik? coba --wait 3000 atau --width 1920 --height 1080")
        sys.exit(1)
    print(f"\n🎉 Selesai!")

if __name__ == '__main__':
    main()
