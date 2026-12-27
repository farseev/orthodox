from sents import S, split
import re
from collections import OrderedDict, Counter
ENT="Forefathers|Fathers|hierarch|hieromartyr|venerable martyr|venerable|prophet|Youths|martyrs|martyr|righteous one|forefeast|great-martyr|feast|protomartyr|saints|church|day|Theotokos|tone|Resurrection|Octoechos|St John|St Ignatius|Synaxis".split('|')
EN='|'.join(sorted(ENT,key=len,reverse=True))
NUM="one two three four five six seven eight nine ten".split()
NP=r"(troparion and kontakion|kontakion and ikos|kontakion|kontakia|troparion|troparia|canon|magnification|Gospel|exapostilarion|hypakoe|Beatitudes|readings|stichera)"
NU='|'.join(NUM)
FREE=set(int(x) for x in '0 2 3 26 28 29 47 80 81 82 98 113 114 129 137 143 144 145 149 150 161 164 165 170 175 181 182 183 186 187 199 200 202 206 207 208 209 212 240 241 242 243 251 252 253 254 255 256 257 259 261 262 263 264 265 266 267 268 269 270 271 272 273 274 275 279 280 281 282 285 287 288 290 292 293 294 295 296 297 298 300 302 311 312 313 314 315 316 327 328 329 331 332 339 349 351 352 364 365 385 386 387 388 392 394 396 398 404 405 14 37 67 78 93 142 178 180 192 197 304 36 122 125 230 258 343'.split())
low=lambda t: t[0].lower()+t[1:] if t and re.match(r'[A-Z][a-z]',t) and not re.match(r'(St|Tone|Ode|Psalm|Epistle|Gospel|Theotokion|Litiya|Great|Little|Augmented|Octoechos|Trisagion|Dogmatikon|Alleluia|Matins|Evlog|Beatitudes|Praises|Saturday|Sunday)\b',t) else t
ALIAS=[(r"six of the Resurrection \(Tone 5\)","six of the Resurrection"),(r"The Ten Martyrs of Crete","the ten Martyrs of Crete"),(r"following the order given for 26 May","following the order of 26 May"),(r"\(with the particulars","(particulars"),
 (r"Liturgy of St John Chrysostom","@LJC"),(r"the troparion|the kontakion",lambda m:m.group(0)[4:]),(r"\b(their|his) (kontakion and ikos)",r"\2"),(r", then ",", "),(r"that of the",r"troparion of the"),(r"only kontakion of the Forefathers","kontakion of the Forefathers only"),
 (r"\(from the Forefathers' service\) ",""),(r"@LIC: (three|six|eight|ten) of","@LIC: \\1 stichera of"),(r"Octoechos \(Tone 5\)","Octoechos"),(r"Daily Vespers","daily Vespers"),
 (r"resurrectional troparion and troparion","resurrectional troparion, troparion"),(r"troparion of the church and Glory","x"),
 (r"^(Hi|hi)s troparion","troparion"),(r"his Beatitudes","Beatitudes"),(r'" his\b','"'),(r"\bhis (kontakion|troparion)",r"\1"),(r", and the Theotokion",", with the Theotokion"),(r" and the Theotokion",", with the Theotokion"),
 (r"Augmented Litany, (the )?First Hour and dismissal","@ALF"),(r"daily Doxology; @ALF","daily Doxology; @ALF"),(r"forefeast troparion|Forefeast troparion","troparion of the forefeast"),(r"In place of|Festal hymn","In place of"),
 (r"graduals and prokeimenon","graduals, prokeimenon"),(r"Graduals and prokeimenon","Graduals, prokeimenon"),(r"prokeimenon and alleluia","prokeimenon, alleluia"),(r"alleluia and communion verse","alleluia, communion verse"),(r"Great Doxology and troparion","Great Doxology, troparion"),(r"exapostilaria of both saints","exapostilaria of the saints"),(r"\band of the forefeast again","of the forefeast"),(r"the First Hour","the First Hour")]
def norm(s):
    s=s.replace('At "Lord, I have cried"','@LIC').replace('At "God is the Lord"','@GL')
    s=re.sub(rf"\b([Tt]he )?({EN})(?:'s|') {NP}\b",r"\3 of the \2",s)
    s=s.replace('of the St ','of St ')
    s=re.sub(rf"\bthe ({EN})(?:'s|')(?= on \d)",r"of the \1",s)
    s=re.sub(rf"\bthe festal (kontakion and ikos)",r"\1 of the feast",s); s=re.sub(rf"\bthe forefeast (kontakion and ikos)",r"\1 of the forefeast",s)
    s=re.sub(r"\bthe (first|second) festal canon on",r"\1 canon of the feast on",s)
    s=re.sub(r"\bthe (kontakion|kontakia|hypakoe|ikos|troparion|troparia|Beatitudes|stichera|readings|Gospel|Epistle|canon|resurrectional|exapostil)",r"\1",s)
    s=re.sub(r"\b(\w+) stichera (of the [a-z -]+?) at the Praises",r"At the Praises: \1 stichera \2",s); s=s.replace("Four stichera at the Praises","At the Praises: four stichera")
    s=s.replace("Octoechos first on","first canon of the Octoechos on").replace("second on","second canon on").replace("Octoechos (first) on","first canon of the Octoechos on")
    s=s.replace("(church of the Theotokos)","@CT"); s=s.replace("Daily (read)","Daily")
    for a,b in ALIAS: s=re.sub(a,b,s)
    s=re.sub(r"on the (evening)",r"on the \1",s)
    return s
def atoms(s):
    """list of (sep_before, template, args)"""
    s=norm(s.rstrip('.')); Q=[]
    s=re.sub(r'"([^"]+)"',lambda m:(Q.append(m.group(1)),'§')[1],s)
    out=[];cur='';dep=0;i=0;sep=''
    def push():
        nonlocal cur
        if cur.strip(): out.append([sep,cur.strip()])
        cur=''
    while i<len(s):
        c=s[i]
        if c=='(':dep+=1
        if c==')':dep-=1
        if dep==0:
            m=re.match(rf"[,;:] | and (?=(?:(?:{NU}) )?(?:of )?(?:the (?:{EN})|St John|St Ignatius)\b)| and (?=§)| ?§ ?",s[i:])
            if m and not (m.group(0).strip()=='§' and re.match(r'§ (is|or|with|may)\b|§ and',s[i:].strip())):
                g=m.group(0)
                if g.strip()=='§': had=bool(cur.strip()); push(); out.append([' ' if had else sep,'§'])
                if g.strip()=='§':
                    pass
                    sep=' '; i+=len(g)
                    m2=re.match(r'[,;:] |,|;|:',s[i-1:]) if False else None
                    continue
                push(); sep={',':',',';':';',':':':'}.get(g[0],'&'); i+=len(g); continue
        cur+=c;i+=1
    push(); res=[];qi=0
    for sp,t in out:
        E=[];N=[];n=t.count('§');qq=Q[qi:qi+n];qi+=n
        if re.fullmatch(rf"(the )?({EN})",t): t='of '+t
        t=re.sub(rf"\b(the )?({EN})\b(?!'|-)",lambda m:(E.append(m.group(2)),'E')[1] if (m.group(1) or m.group(2).startswith('St')) else m.group(0),t)
        t=re.sub(r'\d+',lambda m:(N.append(m.group(0)),'#')[1],t)
        t=re.sub(r'\b('+'|'.join(NUM)+r')\b',lambda m:(N.append(str(NUM.index(m.group(0).lower())+1)),'#')[1],t,flags=re.I)
        res.append((sp,low(t),qq,E,N))
    return res
if __name__=='__main__':
    import sys
    A={s:atoms(s) for s,i in S.items() if i not in FREE}; C=Counter(a[1] for v in A.values() for a in v)
    print(len(C),sum(map(len,C)),'free',len(FREE),sum(len(s) for s,i in S.items() if i in FREE))
    ex={}
    for x,v in A.items():
        for a in v: ex.setdefault(a[1],S[x])
    for t,n in C.most_common(): print(n,t,'<',ex[t])
    sys.exit()
    A={s:atoms(s) for s in S}; C=Counter(a[1] for v in A.values() for a in v)
    ok={t for t,n in C.items() if n>=2}
    good=[s for s in S if all(a[1] in ok for a in A[s])]; bad=[s for s in S if s not in good]
    used=Counter(a[1] for s in good for a in A[s])
    print(len(good),sum(map(len,good)),len(used),sum(map(len,used)),'BAD',len(bad),sum(map(len,bad)))
    print('\n'.join(f'{n} {t}' for t,n in used.most_common())); print('---')
    for s in bad: print(S[s],'|',' ¦ '.join(a[1] for a in A[s] if a[1] not in ok))
