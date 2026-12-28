import json,sys
from PIL import Image
d=sys.argv[1]; L=json.load(open(d+'/list.json')); T=[]
for k,l in L.items():
    tot=sum(x[1] for x in l)
    for share in (.3,.62,.98):
        a=0
        for f,s in l:
            a+=s
            if a>=tot*share: T.append(f);break
o=Image.new('RGB',(12*200,-(-len(T)//12)*432),'#888')
for i,f in enumerate(T): o.paste(Image.open(d+'/'+f).resize((195,422)),(i%12*200,i//12*432))
o.save(sys.argv[2])
