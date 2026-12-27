import json,re
from collections import OrderedDict
D=json.load(open('/tmp/calendar-work/cal.json'))
L="zh ms ta id vi th ko ja tl es pt fr de el ar ro hi".split()
def nodes(o,p=''):
    if isinstance(o,dict):
        if 'ru' in o and isinstance(o.get('en'),str): yield p,o
        for k,v in o.items():
            if k!='tr': yield from nodes(v,p+'.'+k)
    elif isinstance(o,list):
        for v in o: yield from nodes(v,p)
if __name__=='__main__':
    R=OrderedDict()
    for d in sorted(D):
        if '2026-12-27'<=d<='2027-01-31':
            for p,o in list(nodes(D[d]))+[('title',dict(D[d]['title'],ru=D[d]['titleRu']))]:
                t=o.get('tr',o); m=[l for l in L if not t.get(l)]
                if m: R.setdefault((p,' '.join(m)),OrderedDict()).setdefault((o['ru'],o['en']),d)
    for k,v in R.items(): print(k,len(v),sum(len(e) for _,e in v))
