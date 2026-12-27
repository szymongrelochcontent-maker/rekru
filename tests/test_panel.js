// node tests/test_panel.js : logika panelu na atrapie usług Google
const M=require('./atrapa_google.js'),c=M.ctx,A=require('assert');const err=(f,r)=>{try{f()}catch(e){A.match(e.message,r);return}A.fail('brak błędu '+r)};
c.uruchom();const ile=Object.keys(M.files).length;c.uruchom();A.equal(Object.keys(M.files).length,ile);A.equal(M.trig.length,1);
const tyt=M.items.map(i=>i.t);A.equal(new Set(tyt).size,tyt.length,'powtórzone pytania');
{const spr=()=>{const i=M.items.findIndex(x=>x.t==='Jaki styl CV do Ciebie pasuje?');A.deepEqual(M.items.slice(i-3,i).map(x=>x.t),['Klasyczny','Nowoczesny','Redakcyjny'].map(x=>'Układ CV: '+x));A(M.items.slice(i-3,i).every(x=>x.img>10000));A.equal(M.items.length,tyt.length)};spr();c.pokazUkladyCV();spr()}
c.doGet({parameter:{}});A.match(M.props.adres,/exec$/);c.klientProbny();c.klientProbny();
const L=()=>M.books[M.props.lista].getSheetByName('Klienci').r;const k=L()[1][8],l=L()[1][3];A.equal(l,M.props.adres+'?k='+k);const B=M.books[L()[1][4].match(/F\d{30}/)[0]];
M.kto('');for(const f of['uruchom','pokazUkladyCV','adresy','klientProbny','wlaczPowiadomienia','wylaczPowiadomienia','powiadomKlientow','poFormularzu'])err(()=>c[f]({}),/Brak dost/);
err(()=>c.panelDane('zle'),/nieprawid/);err(()=>c.panelDane('a'.repeat(64)),/nieaktywny/);
let d=c.panelDane(k);A.deepEqual([d.wybor.length,d.zatwierdz.length,d.toku.length],[1,1,1]);A(!JSON.stringify(d).includes('uwagi'));
const z=d.zatwierdz[0];err(()=>c.panelZatwierdz(k,'T-2',{1:'x'},z.wersja),/gwiazdk/);err(()=>c.panelZatwierdz(k,'T-1',{},z.wersja),/zmieniła/);
M.files[z.cv.id].upd=new Date(2e12);err(()=>c.panelZatwierdz(k,'T-2',{1:'x',2:'Nie'},z.wersja),/zmieniły/);
const w2=c.panelDane(k).zatwierdz[0].wersja;c.panelZatwierdz(k,'T-2',{1:'=IMPORTXML("a")',2:'+48 600'},w2);
const P=B.getSheetByName('Pytania').r;A.equal(P[1][4],'=IMPORTXML("a")');A.equal(P[2][4],'+48 600');A.equal(B.getSheetByName('Zgody').r.length,2);
err(()=>c.panelZatwierdz(k,'T-2',{1:'x',2:'y'},w2),/zmieniła/);
c.panelWybor(k,'T-1',true,'');err(()=>c.panelWybor(k,'T-1',true,''),/zmieniła/);c.panelZglos(k,'T-3','Odmowa','=x');err(()=>c.panelZglos(k,'T-3','xx',''),/Wybierz/);
A.equal(c.panelPlik(k,z.cv.id).typ,'application/pdf');err(()=>c.panelPlik(k,M.props.lista),/Nie znalaz/);
c.panelWgraj(k,'../Moje CV.pdf',Buffer.from('a').toString('base64'));err(()=>c.panelWgraj(k,'a.html','YQ=='),/PDF/);
// drugi klient z formularza, izolacja
const odp=[['Imię i nazwisko','Anna Druga'],['E-mail do aplikacji','A@x.pl'],['Jaka umowa wchodzi w grę?',['B2B','Freelance']]].map(([t,r])=>({getItem:()=>({getTitle:()=>t}),getResponse:()=>r}));
c.poFormularzu({response:{getItemResponses:()=>odp}});c.poFormularzu({response:{getItemResponses:()=>odp}});A.equal(L().length,3);const k2=L()[2][8];
A.equal(c.panelDane(k2).toku.length,0);err(()=>c.panelZglos(k2,'T-3','Odmowa',''),/zmieniła/);err(()=>c.panelPlik(k2,z.cv.id),/Nie znalaz/);
// podpięcie cudzego pliku nie wycieknie
const B2=M.books[L()[2][4].match(/F\d{30}/)[0]];const ap=B2.getSheetByName('Aplikacje');const row=Array(28).fill('');row[0]='X';row[19]='Z1';row[20]='Zatwierdzenie';row[24]=z.cv.url;ap.appendRow(row);A.equal(c.panelDane(k2).zatwierdz[0].cv,null);
M.kto('ja@x.pl');const m0=M.mails.length;c.powiadomKlientow();c.powiadomKlientow();A.equal(M.mails.length,m0+1);
L()[1][2]='NIE';err(()=>c.panelDane(k),/nieaktywny/);console.log('wszystkie testy OK, maile:',M.mails.length,'pytania:',tyt.length)
