# agrupa entidades R12 (POLYLINE+VERTEX+SEQEND = 1) com bbox
def load(path):
    raw=open(path,encoding='latin-1').read().split('\n')
    pairs=[(raw[i].strip(),raw[i+1]) for i in range(0,len(raw)-1,2)]
    i0=[k for k,(c,v) in enumerate(pairs) if c=='2' and v.strip()=='ENTITIES'][0]+1
    i1=[k for k,(c,v) in enumerate(pairs) if k>i0 and c=='0' and v.strip()=='ENDSEC'][0]
    ents=[];k=i0
    while k<i1:
        j=k+1
        while j<i1 and pairs[j][0]!='0': j+=1
        typ=pairs[k][1].strip()
        if typ=='POLYLINE':
            while not (pairs[j][0]=='0' and pairs[j][1].strip()=='SEQEND'): 
                j+=1
                while j<i1 and pairs[j][0]!='0': j+=1
            j+=1
            while j<i1 and pairs[j][0]!='0': j+=1
        grp=pairs[k:j]
        L=next((v.strip() for c,v in grp if c=='8'),'')
        xs=[float(v) for c,v in grp if c in('10','11')]; ys=[float(v) for c,v in grp if c in('20','21')]
        t=next((v for c,v in grp if c=='1'),'')
        if typ=='POLYLINE':  # ignora o ponto 0,0 do cabeçalho
            xs=xs[1:];ys=ys[1:]
        ents.append(dict(t=typ,L=L,xs=xs,ys=ys,txt=t,grp=grp))
        k=j
    return pairs[:i0],ents,pairs[i1:]
