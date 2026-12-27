import sys,json,re;sys.path.insert(0,'/tmp/calendar-work')
from dsl import *; from chk import load
P=json.load(open('plan.json')); FI={v:i for i,(k,v) in enumerate(P['F'])}; TI={t:i for i,t in enumerate(P['T'])}; QI={q:i for i,q in enumerate(P['Q'])}; EI={e:i for i,e in enumerate(P['E'])}
LANGS="zh ms ta id vi th ko ja tl es pt fr de el ar ro hi my km lo ml".split()
R={l:load(l) for l in LANGS}
C=dict(comma=', ',semi='; ',colon=': ',and_=' and ',dash=' — ',sp=' ',end='.',q=('«','»'),join=' ')
CFG={l:dict(C) for l in LANGS}
for l,a in dict(es=' y ',pt=' e ',fr=' et ',de=' und ',ro=' și ',el=' και ',vi=' và ',ms=' dan ',id=' dan ',tl=' at ',th=' และ ',ko=', ',ta=', ',hi=' और ',ar=' و').items(): CFG[l]['and_']=a
CFG['zh'].update(comma='，',semi='；',colon='：',and_='、',dash='——',sp='',end='。',q=('「','」'),join='')
CFG['ja'].update(comma='、',semi='；',colon='：',and_='、',dash='——',sp='',end='。',q=('「','」'),join='')
CFG['ko'].update(q=('「','」')); CFG['hi'].update(end='।'); CFG['th'].update(comma=' ',end='')
CFG['ar'].update(comma='، ',semi='؛ '); CFG['el'].update(semi='· '); CFG['de'].update(q=('„','“')); CFG['ro'].update(q=('„','”'))
CFG['fr'].update(q=('«\u00a0','\u00a0»'),semi=' ; ',colon=' : ')
CFG['my'].update(comma='၊ ',semi='။ ',colon=' - ',and_='နှင့် ',dash=' - ',end='။',q=('“','”'))
CFG['km'].update(comma=' ',semi=' ',colon='៖ ',and_=' និង',dash=' ',end='។',q=('«','»'))
CFG['lo'].update(and_=' ແລະ ',dash=', ',q=('«','»'))
CFG['ml'].update(and_=', ',dash=', ',q=('“','”'))
BUR=str.maketrans('0123456789','၀၁၂၃၄၅၆၇၈၉')
KEEP=dict(es='Evangelio Epístola Gran Litia Hora Entrada',pt='Evangelho Epístola Grande Lítia',fr='Évangile Épître Grande Entrée Litie Prime',
 ro='Evanghelie Evanghelia Apostol Doxologia Ectenia Litie Fericirile Fericirile: Cântarea: Psalmul Dogmatica Binecuvântările Ceasul',vi='Theotokion Tin Alleluia Dogmatikon Đại Kinh Nhập Evlogitaria Litia Thánh Typika',
 ms='Theotokion Injil Bacaan Doksologi Sabda Dogmatikon Perarakan Evlogitaria Litia Kidung Mazmur Litani Nada Jam',id='Theotokion Injil Bacaan Doksologi Sabda Dogmatikon Perarakan Evlogitaria Litia Kidung Mazmur Litani Jam',
 tl='Theotokion Ebanghelyo Epistola Dakilang Litiya Salmo Pagpasok',el='Μεγάλη Λιτή Ευαγγέλιον Απόστολος Εκτενής Ψαλμός Μικρά')
DELOW='In Nach Bei Zur Zu An Am Das Die Der Kein Vor Tägliche'.split()
PL={5,51,52,53,59,70,75,79,88,124,93,95,108,106,107,156,148,149,154,155,91,146,60,57,159}; FE={11,24,32,54,74,89,128,137,47}
def mid(l,s):
    w=s.split(' ')[0]
    if l=='de': return s[0].lower()+s[1:] if w in DELOW else s
    if l in KEEP and w not in KEEP[l].split() and s[:1].isupper() and not s.startswith(tuple(x.split()[0] for x in R[l]['E'] if x[:1].isupper())): return s[0].lower()+s[1:]
    return s
def quote(l,q): c=CFG[l]['q']; return c[0]+R[l]['Q'][QI[q]]+c[1]
def sent(l,s):
    if s=='\u0001': return R[l]['B'][0]
    r=R[l]; c=CFG[l]
    if s in FI:
        qs=re.findall(r'"([^"]+)"',s); t=r['F'][FI[s]]
        for i,q in enumerate(qs): t=t.replace(f'[{i+1}]',quote(l,q))
        if l=='fr': t=re.sub(r' ([;:?])','\u00a0\\1',t)
        return t
    A=atoms(s); out='';prev=None;g='al'
    for k,(sp,t,q,E,N) in enumerate(A):
        ti=TI[t]; x=r['T'][ti]; es=[r['E'][EI[e]] for e in E]
        if l=='ro' and es:
            if ti==6: g='a' if prev=='§' else g
            else: g='ale' if ti in PL else 'a' if ti in FE else 'al'
            es=[re.sub(r'^al ',g+' ',e) for e in es]
        for e in es: x=x.replace('%',e,1)
        for n in N: x=x.replace('#',n,1)
        for y in q: x=x.replace('§',quote(l,y),1)
        if t!='§': x=mid(l,x) if k else x
        if k==0: out=x[0].upper()+x[1:]
        else:
            if sp==' ': j=c['sp'] if (t=='§' and prev!='§') or t.startswith('(') else c['dash']
            else: j={',':c['comma'],';':c['semi'],':':c['colon'],'&':c['and_']}[sp]
            if t.startswith('(') and l in('zh','ja'): j=''
            if l=='th' and sp==',' and (t=='§' or prev=='§') : j=' '
            out+=j+x
        prev='§' if t=='§' else t
    if l=='ro': out=re.sub(r'(troparul|canonului|canoanele|slujba|rânduiala|condacul) (?:ale|al|a) ',r'\1 ',out)
    if l=='ja': out=re.sub(r'第(\d+)カフィズマ、(\d+)・(\d+)',r'第\1・第\2・第\3カフィズマ',out)
    if l=='zh': out=re.sub(r'第(\d+)圣咏段，(\d+)、(\d+)',r'第\1、第\2、第\3圣咏段',out)
    if l=='ko': out=re.sub(r'제(\d+) 카티스마, (\d+)·(\d+)',r'제\1·제\2·제\3 카티스마',out)
    out=out.replace('  ',' ').rstrip(' ')
    out=out.replace('(',' (') if l=='ko' and 0 else out
    if l=='fr': out=re.sub(r' ([;:?])','\u00a0\\1',out)
    return out+(c['end'] if not out.endswith(c['end']) or not c['end'] else '')
def para(l,q):
    c=CFG[l]['join']; o=c.join(sent(l,x) for x in q)
    return re.sub(r'\d+',lambda m:m.group(0).translate(BUR),o) if l=='my' else o
if __name__=='__main__':
    from sents import P as PP
    ids=[int(x) for x in sys.argv[2:]]; ls=sys.argv[1].split(',') if sys.argv[1]!='all' else LANGS
    for i in ids:
        print('##',i,PP[i][2]['en'])
        for l in ls: print(l,'|',para(l,PP[i][3]))
