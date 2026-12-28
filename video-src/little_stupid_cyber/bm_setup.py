"writes cstartsb.json and links the English frames that the BM cut can reuse"
import json,os,shots as Q; S='/tmp/claude-0/s/127974121083/scratchpad/'; json.dump(dict(st=Q.STARTS,fx=Q.FX),open(S+'cstartsb.json','w'))
e=json.load(open(S+'cstarts.json'))['st']; b=Q.STARTS; os.makedirs(S+'cfb',exist_ok=True); r=[]
for i in range(36):
    n=b[i+1]-b[i]
    if n<=e[i+1]-e[i] and i+1 not in(8,9,12,18,26,30):   # BM signs or timing inside the shot
        r.append(i+1)
        for k in range(n):
            p=S+f'cfb/{b[i]+k:05d}.png'
            if not os.path.exists(p): os.link(S+f'cf/{e[i]+k:05d}.png',p)
print('reuse',r,'frames',len(os.listdir(S+'cfb')),'of',b[-1],'shot 5:',b[5]-b[4])
