from miss import *
BP="Summarised in our own words from the Service Instructions of the Moscow Patriarchate Publishing House (azbyka.ru); orders given for a church of the Theotokos."
def split(s):
    s=s.replace(BP,'\u0001').strip()
    # sentence split: end mark + optional closing quote/paren, then space and capital/quote
    out=re.split(r'(?<=[.…:?!])(?<!St\.)\s+(?=\u0001)|(?<=\.)(?<!St\.)(?<!a\.m\.)\s+(?=["A-Z0-9\u0001(])',s)
    return [x for x in out if x]
S=OrderedDict(); P=[]
for d in sorted(D):
    if '2026-12-27'<=d<='2027-01-13':
        for p,o in nodes(D[d]):
            if p.startswith('.rubric') and not o.get('es'):
                q=split(o['en']); P.append((d,p,o,q))
                for x in q:
                    if x!='\u0001': S.setdefault(x,len(S))
if __name__=='__main__':
    print(len(P),len(S),sum(map(len,S)))
    for x,i in S.items():
        if i>=0: print(f'{i}|{x}')
