#!/usr/bin/env python3
"""Add one tile's collision to a map that already has vmaps, without extracting the whole map again.

  python3 vmap_add_tile.py OLD_VMTREE NEW_VMTREE NEW_VMTILE OUT_DIR

NEW_*: vmap4_extractor and vmap4_assembler's output for a game folder that holds only that tile (and its models). Writes
the joined .vmtree and the .vmtile with its tree indexes moved, checks both, and lists the tile's models in names.txt.
Copy those .vmo files too; a name that ends in a NUL byte is a file without the .vmo extension."""
import struct,sys,random,os
def rd(p):
    b=open(p,'rb').read(); assert b[:4]==b'VMAP' and b[8]==1 and b[9:13]==b'NODE',b[:16]
    lo=struct.unpack_from('<3f',b,13);hi=struct.unpack_from('<3f',b,25);n=struct.unpack_from('<I',b,37)[0]
    t=list(struct.unpack_from('<%dI'%n,b,41));o=41+4*n;c=struct.unpack_from('<I',b,o)[0]
    return b[:13],lo,hi,t,list(struct.unpack_from('<%dI'%c,b,o+4)),b[o+4+4*c:]
f2i=lambda f:struct.unpack('<I',struct.pack('<f',f))[0]; i2f=lambda i:struct.unpack('<f',struct.pack('<I',i))[0]
NINF,PINF=0xFF800000,0x7F800000
def shift(t,dn,do):
    """node offsets +dn, leaf object offsets +do; walked from the root as only nodes may be changed"""
    t=list(t); st=[0]
    while st:
        n=st.pop(); w=t[n]; ax=w>>30; bvh2=w>>29&1; off=w&~(7<<29)
        if ax==3: t[n]=(w&(7<<29))|(off+do); continue
        t[n]=(w&(7<<29))|(off+dn)
        if bvh2 or t[n+1]!=NINF: st.append(off)      # one-sided nodes: the absent child's offset is another node's
        if not bvh2 and t[n+2]!=PINF: st.append(off+3)
    return t
def cand(tree,x,y):
    """primitives a vertical ray at x, y may meet"""
    h,lo,hi,t,ob,_=tree; out=set(); st=[0]
    while st:
        n=st.pop(); w=t[n]; ax=w>>30; bvh2=w>>29&1; off=w&~(7<<29)
        if ax==3: out|=set(ob[off:off+t[n+1]]); continue
        l,r=i2f(t[n+1]),i2f(t[n+2]); p=(x,y)[ax] if ax<2 else None
        if bvh2:
            if p is None or l<=p<=r: st.append(off)
        else:
            if t[n+1]!=NINF and (p is None or p<=l): st.append(off)
            if t[n+2]!=PINF and (p is None or p>=r): st.append(off+3)
    return out
if __name__=='__main__':
    A,B=rd(sys.argv[1]),rd(sys.argv[2]); K=len(A[4]); assert sorted(A[4])==list(range(K)) and sorted(B[4])==list(range(len(B[4])))
    ta,tb=A[3],B[3]
    # out: [root][old root copy, new root copy][old rest..., new rest...]; children sit side by side (off, off+3)
    N=len(ta); base=N+6; tb2=shift(tb,base,K)
    tree=ta+ta[:3]+tb2[:3]+tb2
    lo=tuple(map(min,A[1],B[1]));hi=tuple(map(max,A[2],B[2]))
    tree[0:3]=[(0<<30)|N,f2i(A[2][0]),f2i(B[1][0])]
    C=(A[0],lo,hi,tree,A[4]+[v+K for v in B[4]],A[5])
    os.makedirs(sys.argv[4],exist_ok=True); out=os.path.join(sys.argv[4],os.path.basename(sys.argv[1]))
    open(out,'wb').write(A[0]+struct.pack('<6fI',*lo,*hi,len(tree))+struct.pack('<%dI'%len(tree),*tree)+struct.pack('<I',len(C[4]))+struct.pack('<%dI'%len(C[4]),*C[4])+A[5])
    b=bytearray(open(sys.argv[3],'rb').read()); n=struct.unpack_from('<I',b,8)[0]; o=12; names=set(); boxes={}
    for _ in range(n):
        fl=struct.unpack_from('<I',b,o)[0]
        o+=10+12+12+4; box=None
        if fl&4: box=struct.unpack_from('<6f',b,o); o+=24
        L=struct.unpack_from('<I',b,o)[0]; nm=b[o+4:o+4+L].decode(); o+=4+L; names.add(nm)
        ref=struct.unpack_from('<I',b,o)[0]; struct.pack_into('<I',b,o,ref+K); boxes[ref+K]=(nm,box); o+=4
    assert o==len(b),(o,len(b)); open(os.path.join(sys.argv[4],os.path.basename(sys.argv[3])),'wb').write(b)
    R=rd(out); random.seed(1); bad=0
    for i in range(20000):
        x=random.uniform(R[1][0],R[2][0]);y=random.uniform(R[1][1],R[2][1])
        a=cand(A,x,y) if A[1][0]<=x<=A[2][0] and A[1][1]<=y<=A[2][1] else set(); c=cand(R,x,y)
        if {v for v in c if v<K}!=a: bad+=1
    for r,(nm,box) in boxes.items():       # every new model is reachable from the middle of its box
        if box and r not in cand(R,(box[0]+box[3])/2,(box[1]+box[4])/2): bad+=1; print('unreachable',nm)
    x,y=17066.666+4983.42,17066.666-877.7; hit=[boxes[v][0] for v in cand(R,x,y) if v>=K]
    assert not bad, bad
    print('old prims',K,'new',len(B[4]),'spawns',n,'mismatches',bad,'at start:',sorted(set(hit))[:8]); open(os.path.join(sys.argv[4],'names.txt'),'w').write('\n'.join(sorted(names)))
