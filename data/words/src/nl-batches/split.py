import glob,re,sys
L=["hi","ar","ru","pt"]
en=[l.split('|')[1] for l in open('/tmp/nl/en_all.txt',encoding='utf-8')]
rows=[]
for fn in sorted(glob.glob('/tmp/nl/b*.txt')):
    for ln in open(fn,encoding='utf-8'):
        if ln.strip(): rows.append((fn,ln.rstrip('\n')))
out={l:[] for l in L}; seen={l:{} for l in L}; bad=0
def norm(w):
    w=w.strip()
    w=re.sub(r"^(o|a|os|as)\s+","",w)
    return w.lower()
for i,(fn,ln) in enumerate(rows):
    parts=[p.strip() for p in ln.split('¦')]
    key=parts[0]
    if i>=len(en) or key!=en[i]:
        print("ORDER",fn,i+1,key,"expected",en[i] if i<len(en) else None); bad+=1; break
    if len(parts)!=5: print("PARTS",key,len(parts)); bad+=1; continue
    for l,p in zip(L,parts[1:]):
        f=[x.strip() for x in p.split('|')]
        if len(f)!=4: print("FIELDS",l,key,p); bad+=1; continue
        w,pr,ex,form=f
        if not w or not ex or not form: print("EMPTY",l,key); bad+=1
        if form not in ex: print("NOFORM",l,key,form,"|",ex); bad+=1
        n=norm(w)
        if n in seen[l]: print("DUP",l,key,w,"=",seen[l][n])
        seen[l][n]=key
        out[l].append("|".join([key,w,pr,ex,form]))
for l in L:
    open(f'/tmp/nl/{l}.txt','w',encoding='utf-8').write("\n".join(out[l])+"\n")
print("rows",len(rows),"bad",bad)
