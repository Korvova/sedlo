# put a part on Z=0 in the middle of a 256 mm bed
import sys, struct
for p,o in zip(sys.argv[1::2],sys.argv[2::2]):
    b=bytearray(open(p,'rb').read()); n=struct.unpack('<I',b[80:84])[0]; V=[struct.unpack_from('<9f',b,84+50*i+12) for i in range(n)]; lo=[min(min(v[k],v[k+3],v[k+6]) for v in V) for k in range(3)]; hi=[max(max(v[k],v[k+3],v[k+6]) for v in V) for k in range(3)]; d=[128-(lo[0]+hi[0])/2,128-(lo[1]+hi[1])/2,-lo[2]]
    for i,v in enumerate(V): struct.pack_into('<9f',b,84+50*i+12,*[v[j]+d[j%3] for j in range(9)])
    open(o,'wb').write(b); print('moved to the bed',[round(h-l,1) for l,h in zip(lo,hi)])
