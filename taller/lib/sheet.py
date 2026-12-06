import sys,glob
from PIL import Image
fs=sorted(glob.glob(sys.argv[1]+'/still_*.jpg'));ims=[Image.open(f).resize((270,480)) for f in fs]
n=len(ims);cols=6;rows=(n+cols-1)//cols
c=Image.new('RGB',(270*cols,480*rows),'white')
for i,im in enumerate(ims): c.paste(im,((i%cols)*270,(i//cols)*480))
c.save(sys.argv[1]+'/stills.jpg',quality=80)
