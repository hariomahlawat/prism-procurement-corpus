"""Word sequences found in only one of two GFR texts. Usage: gfr_compare.py FOLDER
FOLDER holds pdftotext output: g17.txt (GFR 2017 as issued, CDA Guwahati copy) and g26.txt (31.01.2026 edition)."""
import re
import sys
S=sys.argv[1].rstrip('/')+'/'
def load(p,a,b):
    out=[]
    for n,t in enumerate(open(S+p,errors='replace').read().split('\f'),1):
        if a<=n<=b:
            t=re.sub(r'General Financial Rules 2017|Ministry of Finance\s*\n?\s*Department of Expenditure|CHAPTER\s*-?\s*\d+','',t,flags=re.I)
            t=t.replace('\u00ad','').replace('-\n','')
            out+=[(w,n) for w in re.findall(r'[a-z0-9]+',t.lower())]
    return out
a=load('g17.txt',37,60);b=load('g26.txt',30,56)
N=3
def sh(x): return {''.join(w for w,_ in x[i:i+N]) for i in range(len(x))}
def novel(x,other,lab):
    J=''.join(w for w,_ in other); cov=[False]*len(x)
    for i in range(len(x)-N+1):
        if ''.join(w for w,_ in x[i:i+N]) in J:
            for k in range(N): cov[i+k]=True
    i=0
    while i<len(x):
        if not cov[i]:
            j=i
            while j<len(x) and not cov[j]: j+=1
            s=' '.join(w for w,_ in x[i:j])
            if not re.fullmatch(r'[\d ]+|([a-z] )+[a-z]?',s): print(lab,x[i][1],'|',' '.join(w for w,_ in x[max(0,i-4):i]),'[',s[:260],']',' '.join(w for w,_ in x[j:j+3]))
            i=j
        else:i+=1
novel(a,b,'OLD');print('=====');novel(b,a,'NEW')
