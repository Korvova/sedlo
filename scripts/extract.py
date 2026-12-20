import sys, os, pypdf
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
r = pypdf.PdfReader(src)
n = len(r.pages); ok = 0; thumbs = []
for i, p in enumerate(r.pages, 1):
    ims = list(p.images)
    if not ims or ims[0].image is None:
        print('NO IMAGE on page', i); continue
    im = ims[0].image.convert('L')
    im.save(os.path.join(out, f'p{i:02d}.png')); ok += 1
    t = im.resize((413, 585), Image.LANCZOS)
    ImageDraw.Draw(t).text((6, 6), f'p{i}', fill=0)
    thumbs.append(t)
per = 15
for s in range(0, len(thumbs), per):
    sheet = Image.new('L', (5*413, 3*585), 255)
    for k, t in enumerate(thumbs[s:s+per]):
        sheet.paste(t, ((k % 5)*413, (k//5)*585))
    sheet.save(os.path.join(out, f'sheet{s//per+1}.png'))
print(os.path.basename(src), 'pages', n, 'extracted', ok, 'sheets', (len(thumbs)+per-1)//per)
