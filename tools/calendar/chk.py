import sys,json
P=json.load(open('/tmp/calendar-work/plan.json'))
def load(l):
    R={};k=None
    for x in open(f'/tmp/calendar-work/phrases/{l}.txt',encoding='utf-8').read().split('\n'):
        if x.startswith('=='): k=x[2:];R[k]=[]
        elif x.strip(): R[k].append(x.strip())
    return R
if __name__=='__main__':
    for l in sys.argv[1:]:
        R=load(l); 
        print(l,{k:(len(R[k]),len(P[k]) if k in P else 1) for k in R})
        for k,f in (('T',lambda s:s),('F',lambda s:s[0])):
            for i,(a,b) in enumerate(zip(P[k],R[k])):
                a=f(a)
                if k=='T':
                    ne=len(__import__('re').findall(r'\bE\b',a)); 
                    if ne!=b.count('%') or a.count('#')!=b.count('#') or a.count('§')!=b.count('§'): print('  T',i,a,'=>',b)
                else:
                    if sorted(__import__('re').findall(r'\[\d\]',a))!=sorted(__import__('re').findall(r'\[\d\]',b)): print('  F',i,a[:60],'=>',b[:80])
                    na=sorted(x for x in __import__('re').findall(r'\d+',a) if len(x)>1); 
                    for x in set(na):
                        if x not in b.replace(' ','').replace(',','').replace('.','') : print('  F# ',i,x,b[:90])
