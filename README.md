# Atdhe-AD-brands

Katalogu i porosive që hapin blerësit (GitHub Pages).

- `atdheindex.html`: katalogu. Artikujt janë te `const C`, fotot te `const F`, versioni te `const V`.
- `viber.html`: faqja që hap Viber me linkun e blerësit.
- `printo.html`: fletëporosia si A4. App-i e dërgon fletën pas `#` (base64url JSON, nuk shkon te serveri). `?m=p` printon menjëherë, `?m=v` vetëm shikim, `?m=s` dërgim në Viber (PDF me ndarje, ose tekst te biseda e blerësit). PDF-ja bëhet me `jspdf.umd.min.js` (jsPDF 2.5.1, MIT); paraqitja duhet të mbetet njësoj me `pdf()` të app-it.
- `logo.svg`: logoja në krye të katalogut (gold, për sfond vishnje).
- `foto/`: fotot e artikujve.

## Ku shkojnë porositë

Blerësi shtyp "SHIH POROSINË TËNDE", sheh krejt porosinë në një listë (klasa `rv` te `body`) dhe vetëm aty del "AUTORIZO POROSINË".

"AUTORIZO POROSINË" e dërgon porosinë te funksioni `dergo_porosi` i projektit Supabase `adbrands-porosi`. Çelësi te faqja është publik: lejon vetëm dërgimin, jo leximin. App-i i lexon porositë te POROSI TË REJA. Nëse dërgimi dështon, blerësit i del Viber si rezervë.

## Nga vijnë të dhënat

Burimi është app-i **Porositë** (artifact `2017ed49-94bd-46e8-9400-8433f6d81c57`), koleksioni `art`. Mos i ndrysho çmimet këtu me dorë.

Linku që dërgon app-i mbart ndryshimet pas versionit të publikuar: `#Emri~<base64url JSON {v,p,r,x,a,o}>`. Nëse `v` nuk është i barabartë me `V`, faqja i injoron, sepse ka version më të ri. Fotot e reja dhe QR kodet kërkojnë publikim.

Artikujt me SKA STOK (të shënuar te app-i, ose pa çmim) shfaqen bardhezi, bien vetë në fund të listës (pas atyre me stok) dhe nuk mund të porositen. Emrat e vjetër (`al`) shkojnë te `const AL`, që linqet e vjetra të mos i kthejnë si dyfisha.

## SKA STOK i çastit

App-i e shkruan gjendjen te tabela `gjendja` (Supabase, një rresht: `d = [[emri, 1/0]]`) pas çdo ndryshimi. Faqja e lexon në hapje, çdo minutë dhe para dërgimit të porosisë, prandaj vlen edhe për linqet e vjetra dhe QR kodet. Çelësi publik vetëm e lexon. Pa lidhje mbetet gjendja e publikuar te `C`.

## Pa çmime për një blerës ("Ndalo katalogun")

App-i e shkruan emrin e linkut te tabela `pa_cmime` (Supabase). Faqja pyet funksionin `pa_cmime_po` vetëm për emrin e linkut të vet; kur përgjigjja është `true`, çmimet dhe totali nuk shfaqen, por porosia dërgohet si zakonisht. Kjo është vetëm fshehje në pamje: çmimet mbeten te kodi i faqes.

## Publikimi ("Publiko katalogun")

1. Lexo koleksionin `art` të app-it dhe ruaje si `art.jsonl`.
2. Shkarko çdo foto që ka id te fusha `im` (jo bosh, jo `-`) nga asetet e app-it në një dosje, me emrin `<id>.jpg`. Mjafton për fotot e reja: ato që janë tashmë te `foto/<emri>-<8 shkronjat e para të id>.webp` nuk duhen më.
3. `python3 mjete/publiko.py art.jsonl dosja-e-fotove pub.json` dhe kontrollo përmbledhjen.
4. Commit dhe push në `main`.
5. Shkruaj `pub.json` te dokumenti `cfg/pub` i app-it, që app-i ta dijë çfarë është publikuar.
