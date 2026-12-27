import sys,json;sys.path.insert(0,'/tmp/calendar-work')
from dsl import *
from collections import OrderedDict
T=OrderedDict();F=OrderedDict();QQ=OrderedDict();EE=OrderedDict()
for s,i in S.items():
    if i in FREE:
        qs=[]
        def r(m): qs.append(m.group(1)); return f'[{len(qs)}]'
        F[re.sub(r'"([^"]+)"',r,s)]=s
        for q in qs: QQ.setdefault(q,1)
    else:
        for sp,t,q,e,n in atoms(s):
            T.setdefault(t,1); [QQ.setdefault(x,1) for x in q]; [EE.setdefault(x,1) for x in e]
json.dump({'T':list(T),'F':[[k,v] for k,v in F.items()],'Q':list(QQ),'E':list(EE)},open('/tmp/calendar-work/plan.json','w'),ensure_ascii=False,indent=0)
for n,X in (('E',EE),('T',T),('F',F),('Q',QQ)):
    print(n,len(X),sum(map(len,X))); print('\n'.join(f'{i}|{x}' for i,x in enumerate(X)))
