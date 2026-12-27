/* orthodox.sg: names of months, weekdays and countries in Burmese, Khmer, Lao and Malayalam.
   Many browsers have no date formats for these languages and would show English or Thai-era dates, so the names are kept here.
   OXL.date(date, locale, options) is Date.toLocaleDateString with these four languages added; OXL.region(code, lang) returns "" when it has no name.
   Loaded before the main script of the home page, calendar, fasting, Liturgy and Dormition pages. */
window.OXL=(function(){
  var N={"my":{"m":["ဇန်နဝါရီ","ဖေဖော်ဝါရီ","မတ်","ဧပြီ","မေ","ဇွန်","ဇူလိုင်","ဩဂုတ်","စက်တင်ဘာ","အောက်တိုဘာ","နိုဝင်ဘာ","ဒီဇင်ဘာ"],"w":["တနင်္ဂနွေနေ့","တနင်္လာနေ့","အင်္ဂါနေ့","ဗုဒ္ဓဟူးနေ့","ကြာသပတေးနေ့","သောကြာနေ့","စနေနေ့"],"f":["{y} {m} {d}၊ {w}","{m} {d}"],"c":{"SG":"စင်္ကာပူ","MY":"မလေးရှား","ID":"အင်ဒိုနီးရှား","TH":"ထိုင်း","PH":"ဖိလစ်ပိုင်","VN":"ဗီယက်နမ်","KH":"ကမ္ဘောဒီးယား","LA":"လာအို","MM":"မြန်မာ","BN":"ဘရူနိုင်း","TL":"အရှေ့တီမော"}},"km":{"m":["មករា","កុម្ភៈ","មីនា","មេសា","ឧសភា","មិថុនា","កក្កដា","សីហា","កញ្ញា","តុលា","វិច្ឆិកា","ធ្នូ"],"w":["ថ្ងៃអាទិត្យ","ថ្ងៃចន្ទ","ថ្ងៃអង្គារ","ថ្ងៃពុធ","ថ្ងៃព្រហស្បតិ៍","ថ្ងៃសុក្រ","ថ្ងៃសៅរ៍"],"f":["{w} ទី{d} {m} {y}","{d} {m}"],"c":{"SG":"សិង្ហបុរី","MY":"ម៉ាឡេស៊ី","ID":"ឥណ្ឌូណេស៊ី","TH":"ថៃ","PH":"ហ្វីលីពីន","VN":"វៀតណាម","KH":"កម្ពុជា","LA":"ឡាវ","MM":"មីយ៉ាន់ម៉ា","BN":"ព្រុយណេ","TL":"ទីម័រលេស្តេ"}},"lo":{"m":["ມັງກອນ","ກຸມພາ","ມີນາ","ເມສາ","ພຶດສະພາ","ມິຖຸນາ","ກໍລະກົດ","ສິງຫາ","ກັນຍາ","ຕຸລາ","ພະຈິກ","ທັນວາ"],"w":["ວັນອາທິດ","ວັນຈັນ","ວັນອັງຄານ","ວັນພຸດ","ວັນພະຫັດ","ວັນສຸກ","ວັນເສົາ"],"f":["{w} ທີ {d} {m} {y}","{d} {m}"],"c":{"SG":"ສິງກະໂປ","MY":"ມາເລເຊຍ","ID":"ອິນໂດເນເຊຍ","TH":"ໄທ","PH":"ຟິລິບປິນ","VN":"ຫວຽດນາມ","KH":"ກຳປູເຈຍ","LA":"ລາວ","MM":"ມຽນມາ","BN":"ບຣູໄນ","TL":"ທິມໍ-ເລສເຕ"}},"ml":{"m":["ജനുവരി","ഫെബ്രുവരി","മാർച്ച്","ഏപ്രിൽ","മേയ്","ജൂൺ","ജൂലൈ","ഓഗസ്റ്റ്","സെപ്റ്റംബർ","ഒക്ടോബർ","നവംബർ","ഡിസംബർ"],"w":["ഞായറാഴ്ച","തിങ്കളാഴ്ച","ചൊവ്വാഴ്ച","ബുധനാഴ്ച","വ്യാഴാഴ്ച","വെള്ളിയാഴ്ച","ശനിയാഴ്ച"],"f":["{y} {m} {d}, {w}","{m} {d}"],"c":{"SG":"സിംഗപ്പൂർ","MY":"മലേഷ്യ","ID":"ഇന്തോനേഷ്യ","TH":"തായ്ലാൻഡ്","PH":"ഫിലിപ്പീൻസ്","VN":"വിയറ്റ്നാം","KH":"കംബോഡിയ","LA":"ലാവോസ്","MM":"മ്യാൻമാർ","BN":"ബ്രൂണൈ","TL":"തിമോർ-ലെസ്റ്റെ"}}};
  function date(d,l,o){
    var n=N[l]; if(!n) return d.toLocaleDateString(l,o);
    var m=n.m[d.getUTCMonth()], v={d:d.getUTCDate(),m:m,y:d.getUTCFullYear(),w:n.w[d.getUTCDay()]};
    if(o.weekday&&!o.day) return v.w;
    if(!o.month) return ""+v.d;
    var f=o.weekday?n.f[0]:n.f[1]+(o.year?" {y}":"");
    if(!o.weekday&&o.year&&(l==="my"||l==="ml")) f="{y} "+n.f[1];
    return f.replace(/\{(\w)\}/g,function(_,k){return v[k];});
  }
  function region(c,l){ return (N[l]&&N[l].c[c])||""; }
  return {date:date,region:region};
})();
