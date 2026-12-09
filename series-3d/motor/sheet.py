import sys
from PIL import Image
fs = sys.argv[2:]; ims = [Image.open(f).resize((270, 480)) for f in fs]
cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * 270, rows * 480))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * 270, (i // cols) * 480))
S.save(sys.argv[1])
