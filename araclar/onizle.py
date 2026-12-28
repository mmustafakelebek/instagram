import sys,json,zlib; sys.path.insert(0,'/home/claude/instagram'); import os; os.chdir('/home/claude/instagram')
import video,cv2,numpy as np
from multiprocessing import Pool
B={b['id']:b for b in json.load(open('bolumler.json'))}; ids=sys.argv[2:]
def f(a):
    i,n=a; v=B[i]['sahneler'][n]; return cv2.resize(video.Sahne(v,3.5,zlib.crc32(i.encode())%9999+n).kare(2.6),(252,448),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    J=[(i,n) for i in ids for n in range(len(B[i]['sahneler']))]
    with Pool(2) as p: K=dict(zip(J,p.map(f,J)))
    M=max(len(B[i]['sahneler']) for i in ids); z=np.zeros((448,252,3),np.uint8)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack([K.get((i,n),z) for n in range(M)]) for i in ids])[...,::-1])
