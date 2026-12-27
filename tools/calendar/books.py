import json,re
K="Matthew Mark Luke John Acts Romans 1Corinthians 2Corinthians Galatians Ephesians Philippians Colossians 1Thessalonians 2Thessalonians 1Timothy 2Timothy Titus Philemon Hebrews James 1Peter 2Peter 1John 2John 3John Jude Genesis Proverbs Isaiah Joel".split()
B='''zh|马太福音|马可福音|路加福音|约翰福音|使徒行传|罗马书|哥林多前书|哥林多后书|加拉太书|以弗所书|腓立比书|歌罗西书|帖撒罗尼迦前书|帖撒罗尼迦后书|提摩太前书|提摩太后书|提多书|腓利门书|希伯来书|雅各书|彼得前书|彼得后书|约翰一书|约翰二书|约翰三书|犹大书|创世记|箴言|以赛亚书|约珥书
ms|Matius|Markus|Lukas|Yohanes|Kisah Para Rasul|Roma|1 Korintus|2 Korintus|Galatia|Efesus|Filipi|Kolose|1 Tesalonika|2 Tesalonika|1 Timotius|2 Timotius|Titus|Filemon|Ibrani|Yakobus|1 Petrus|2 Petrus|1 Yohanes|2 Yohanes|3 Yohanes|Yudas|Kejadian|Amsal|Yesaya|Yoel
id|Matius|Markus|Lukas|Yohanes|Kisah Para Rasul|Roma|1 Korintus|2 Korintus|Galatia|Efesus|Filipi|Kolose|1 Tesalonika|2 Tesalonika|1 Timotius|2 Timotius|Titus|Filemon|Ibrani|Yakobus|1 Petrus|2 Petrus|1 Yohanes|2 Yohanes|3 Yohanes|Yudas|Kejadian|Amsal|Yesaya|Yoel
ta|மத்தேயு|மாற்கு|லூக்கா|யோவான்|அப்போஸ்தலர் பணி|உரோமையர்|1 கொரிந்தியர்|2 கொரிந்தியர்|கலாத்தியர்|எபேசியர்|பிலிப்பியர்|கொலோசையர்|1 தெசலோனிக்கர்|2 தெசலோனிக்கர்|1 திமொத்தேயு|2 திமொத்தேயு|தீத்து|பிலமோன்|எபிரெயர்|யாக்கோபு|1 பேதுரு|2 பேதுரு|1 யோவான்|2 யோவான்|3 யோவான்|யூதா|தொடக்கநூல்|நீதிமொழிகள்|எசாயா|யோவேல்
hi|मत्ती|मरकुस|लूका|योहन|प्रेरितों के काम|रोमियों|1 कुरिन्थियों|2 कुरिन्थियों|गलातियों|इफिसियों|फिलिप्पियों|कुलुस्सियों|1 थिस्सलुनीकियों|2 थिस्सलुनीकियों|1 तीमुथियुस|2 तीमुथियुस|तीतुस|फिलेमोन|इब्रानियों|याकूब|1 पतरस|2 पतरस|1 योहन|2 योहन|3 योहन|यहूदा|उत्पत्ति|नीतिवचन|यशायाह|योएल
vi|Matthêu|Marcô|Luca|Gioan|Công vụ Tông đồ|Rôma|1 Côrintô|2 Côrintô|Galát|Êphêsô|Philípphê|Côlôsê|1 Thêxalônica|2 Thêxalônica|1 Timôthê|2 Timôthê|Titô|Philêmon|Do Thái|Giacôbê|1 Phêrô|2 Phêrô|1 Gioan|2 Gioan|3 Gioan|Giuđa|Sáng thế|Châm ngôn|Isaia|Giôen
th|มัทธิว|มาระโก|ลูกา|ยอห์น|กิจการของอัครสาวก|โรม|1 โครินธ์|2 โครินธ์|กาลาเทีย|เอเฟซัส|ฟีลิปปี|โคโลสี|1 เธสะโลนิกา|2 เธสะโลนิกา|1 ทิโมธี|2 ทิโมธี|ทิตัส|ฟีเลโมน|ฮีบรู|ยากอบ|1 เปโตร|2 เปโตร|1 ยอห์น|2 ยอห์น|3 ยอห์น|ยูดา|ปฐมกาล|สุภาษิต|อิสยาห์|โยเอล
ko|마태오|마르코|루카|요한|사도행전|로마서|1 코린토|2 코린토|갈라티아서|에페소서|필리피서|콜로새서|1 테살로니카|2 테살로니카|1 티모테오|2 티모테오|티토서|필레몬서|히브리서|야고보서|1 베드로|2 베드로|1 요한|2 요한|3 요한|유다서|창세기|잠언|이사야서|요엘서
ja|マトフェイ|マルコ|ルカ|イオアン|使徒行実|ロマ|コリンフ前|コリンフ後|ガラティヤ|エフェス|フィリッピ|コロサイ|フェサロニカ前|フェサロニカ後|ティモフェイ前|ティモフェイ後|ティト|フィリモン|エウレイ|イアコフ|ペトル前|ペトル後|イオアン一|イオアン二|イオアン三|イウダ|創世記|箴言|イサイヤ|イオイリ
tl|Mateo|Marcos|Lucas|Juan|Mga Gawa|Roma|1 Corinto|2 Corinto|Galacia|Efeso|Filipos|Colosas|1 Tesalonica|2 Tesalonica|1 Timoteo|2 Timoteo|Tito|Filemon|Hebreo|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Genesis|Kawikaan|Isaias|Joel
es|Mateo|Marcos|Lucas|Juan|Hechos|Romanos|1 Corintios|2 Corintios|Gálatas|Efesios|Filipenses|Colosenses|1 Tesalonicenses|2 Tesalonicenses|1 Timoteo|2 Timoteo|Tito|Filemón|Hebreos|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Génesis|Proverbios|Isaías|Joel
pt|Mateus|Marcos|Lucas|João|Atos|Romanos|1 Coríntios|2 Coríntios|Gálatas|Efésios|Filipenses|Colossenses|1 Tessalonicenses|2 Tessalonicenses|1 Timóteo|2 Timóteo|Tito|Filêmon|Hebreus|Tiago|1 Pedro|2 Pedro|1 João|2 João|3 João|Judas|Gênesis|Provérbios|Isaías|Joel
fr|Matthieu|Marc|Luc|Jean|Actes|Romains|1 Corinthiens|2 Corinthiens|Galates|Éphésiens|Philippiens|Colossiens|1 Thessaloniciens|2 Thessaloniciens|1 Timothée|2 Timothée|Tite|Philémon|Hébreux|Jacques|1 Pierre|2 Pierre|1 Jean|2 Jean|3 Jean|Jude|Genèse|Proverbes|Isaïe|Joël
de|Matthäus|Markus|Lukas|Johannes|Apostelgeschichte|Römer|1. Korinther|2. Korinther|Galater|Epheser|Philipper|Kolosser|1. Thessalonicher|2. Thessalonicher|1. Timotheus|2. Timotheus|Titus|Philemon|Hebräer|Jakobus|1. Petrus|2. Petrus|1. Johannes|2. Johannes|3. Johannes|Judas|Genesis|Sprüche|Jesaja|Joel
el|Ματθαίος|Μάρκος|Λουκάς|Ιωάννης|Πράξεις|Προς Ρωμαίους|Α΄ Κορινθίους|Β΄ Κορινθίους|Προς Γαλάτας|Προς Εφεσίους|Προς Φιλιππησίους|Προς Κολοσσαείς|Α΄ Θεσσαλονικείς|Β΄ Θεσσαλονικείς|Α΄ Τιμόθεον|Β΄ Τιμόθεον|Προς Τίτον|Προς Φιλήμονα|Προς Εβραίους|Ιακώβου|Α΄ Πέτρου|Β΄ Πέτρου|Α΄ Ιωάννου|Β΄ Ιωάννου|Γ΄ Ιωάννου|Ιούδα|Γένεσις|Παροιμίαι|Ησαΐας|Ιωήλ
ar|متى|مرقس|لوقا|يوحنا|أعمال الرسل|رومية|1 كورنثوس|2 كورنثوس|غلاطية|أفسس|فيلبي|كولوسي|1 تسالونيكي|2 تسالونيكي|1 تيموثاوس|2 تيموثاوس|تيطس|فليمون|العبرانيين|يعقوب|1 بطرس|2 بطرس|1 يوحنا|2 يوحنا|3 يوحنا|يهوذا|التكوين|الأمثال|إشعياء|يوئيل
ro|Matei|Marcu|Luca|Ioan|Faptele Apostolilor|Romani|1 Corinteni|2 Corinteni|Galateni|Efeseni|Filipeni|Coloseni|1 Tesaloniceni|2 Tesaloniceni|1 Timotei|2 Timotei|Tit|Filimon|Evrei|Iacov|1 Petru|2 Petru|1 Ioan|2 Ioan|3 Ioan|Iuda|Facerea|Pilde|Isaia|Ioil'''
Z=dict(zh='端',ta='சாகாலோ',hi='ज़ाचालो',th='ซาชาโล',ko='자찰로',ja='ザチャロ',ar='زاتشالو',ro='zaceala')
M=dict(zh='自中间起',ms='dari pertengahan',id='dari tengah',ta='நடுவிலிருந்து',hi='मध्य से',vi='từ giữa đoạn',th='ตั้งแต่กลางบท',ko='중간부터',ja='半ばより',tl='mula sa gitna',es='desde la mitad',pt='a partir do meio',fr='à partir du milieu',de='ab der Mitte',el='από του μέσου',ar='من المنتصف',ro='de la jumătate')
from opencc import OpenCC; cc=OpenCC('s2twp')
R={}
for l in B.split('\n'):
    p=l.split('|'); assert len(p)==31,(p[0],len(p)); R[p[0]]=p[1:]+[Z.get(p[0],'zachalo'),M[p[0]]]
R['zh-hant']=[cc.convert(x) for x in R['zh']]
js='''/* Bible book names in the readings, by language (order: BOOK_KEYS, then the word "zachalo" and "from the middle") */
const BOOK_KEYS=%s;
const BOOK_ABBR={Mt:"Matthew",Mk:"Mark",Lk:"Luke",Jn:"John",Rom:"Romans",Cor:"Corinthians",Gal:"Galatians",Eph:"Ephesians",Phil:"Philippians",Col:"Colossians",Thess:"Thessalonians",Tim:"Timothy",Tit:"Titus",Heb:"Hebrews",Jas:"James",Pet:"Peter",Gen:"Genesis",Prov:"Proverbs",Is:"Isaiah"};
const BOOK_T=%s;
function refTr(s){
  const l=L(), t=BOOK_T[l]; if(!t||!s) return s;
  let hit=false;
  let o=s.replace(/^(?:([123]) )?([A-Z][a-z]+)\\.?\\s*(?=\\d)/,(m,n,b)=>{ const i=BOOK_KEYS.indexOf((n||"")+(BOOK_ABBR[b]||b)); if(i<0) return m; hit=true; return t[i]+" "; });
  if(!hit) return s;
  const N=BOOK_KEYS.length;
  o=o.replace(/, from the middle/g,(l.slice(0,2)==="zh"||l==="ja"?"，":", ")+t[N+1]);
  return l.slice(0,2)==="zh" ? o.replace(/\\(zachalo (\\d+)/g,"（第$1"+t[N]).replace(/\\)$/,"）") : o.replace(/zachalo/g,t[N]);
}
function zachTr(z){
  const l=L(), t=BOOK_T[l], N=BOOK_KEYS.length; if(l==="ru") return "зач. "+z;
  const m=String(z).match(/^(\\d+)/), mid=/от полу/.test(z); if(!m) return "zachalo "+z;
  const w=t?t[N]:"zachalo", f=mid?(", "+(t?t[N+1]:"from the middle")):"";
  return l.slice(0,2)==="zh" ? "第"+m[1]+w+f : w+" "+m[1]+f;
}
/* dates of saints: Russian abbreviations made neutral for the other languages */
function yrTr(s){
  if(L()==="ru"||!s) return s;
  const o=String(s).replace(/ок\\. ?/g,"~").replace(/после ?/g,">").replace(/ до Р\\. ?Х\\.?/g," BC").replace(/ (?:вв?|г|гг)\\./g,"").replace(/нач\\. ?/g,"~");
  return /[а-яё]/i.test(o)?s:o;
}
'''%(json.dumps(K),json.dumps(R,ensure_ascii=False,separators=(',',':')))
p='../../calendar.html'; h=open(p,encoding='utf-8').read()
if 'BOOK_KEYS' in h: h=re.sub(r'/\* Bible book names in the readings.*?\n}\n(?=function trOf)',lambda m:'',h,flags=re.S)
h=h.replace('function trOf(obj)',js+'function trOf(obj)',1)
h=h.replace("r.ref_tr[L()] : (r.ref_en||r.ref));","r.ref_tr[L()] : refTr(r.ref_en||r.ref));").replace("/зач|zachalo/.test(refText)","/зач|zachalo/.test(L()===\"ru\"?r.ref:(r.ref_en||r.ref))")
h=h.replace("tr.innerHTML=esc(trText||s.en||\"\")+(s.years?(' <span class=\"yr\">'+esc(s.years)+'</span>'):\"\");","tr.innerHTML=esc(trText||s.en||\"\")+(s.years?(' <span class=\"yr\" dir=\"ltr\">'+esc(yrTr(s.years))+'</span>'):\"\");")
h=h.replace('  html[dir=rtl] .cs-t{direction:ltr;text-align:right}\n','')
if '\nhtml[dir=rtl] .cs-t{' not in h: h=h.replace('\n.hymn .cs-t{font-style:italic}','\nhtml[dir=rtl] .cs-t{direction:ltr;text-align:right}\n.hymn .cs-t{font-style:italic}',1)
h=h.replace('(L()==="ru"?"зач.":"reading")+" "+r.zach)','zachTr(r.zach))')
open(p,'w',encoding='utf-8').write(h); print(h.count('refTr('),h.count('yrTr('),h.count('[dir=rtl] .cs-t{'))
