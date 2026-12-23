# Sito di presentazione

[English](README.md) · Italiano

**[Sito di SparkLine Studio](https://sparkline.studio/)**

Sorgenti del sito che presenta SparkLine Studio. Il sito è statico e si
genera in locale con Python 3.11 o successivo, senza altre dipendenze.

[Piano e verifiche del restyling «Dal disegno al pezzo»](PIANO-SITO.md)

## Sorgenti

Il [programma](https://github.com/FerX/sparkline-studio) e il suo
[sito](https://github.com/FerX/sparkline-studio-site) sono separati.
Per generare il sito bastano i file di questo repository. Per produrre
nuove schermate indica una copia locale dell’app in `SPARKLINE_APP` e
usa solo progetti di esempio. Controlla ogni immagine prima di pubblicarla.

## Generare e guardare

```sh
python3 build.py --serve
```

Il comando scrive il sito in `public/` e lo serve su
`http://localhost:4173/`. Senza `--serve` genera soltanto. La generazione
fallisce se un collegamento interno o un’immagine non esiste. L’anteprima
locale vieta al browser di conservare le pagine: dopo una nuova generazione
basta ricaricare.

## Com’è fatto

Barra in alto con i menu, il cambio di lingua, il tema e il pulsante
Download; pagina; piè di pagina con le aree, il progetto e la revisione
dell’applicazione. Il tema è scuro; il pulsante in alto a destra passa a
quello chiaro e la scelta resta memorizzata nel browser.

- Il percorso di lettura comprende 16 tappe. Dalla home passa ai Video,
  alla Galleria progetti, alle undici aree, alla storia del progetto e al
  Download. La pagina generale delle funzioni raccoglie la ricerca e
  l’indice dei comandi. L’ordine è in `tour()` di `build.py`.
- Nella **barra in alto** Job e pagine e Assistente AI portano direttamente
  alle rispettive pagine. Disegna, Genera, Taglia e Progetto aprono tendine
  con icone, titoli brevi e collegamenti. Passare il mouse mostra la tendina,
  un clic la tiene aperta. Si può usare anche Invio o Spazio, poi Tab per
  passare ai collegamenti ed Esc per chiudere. Sulle pagine di area è
  evidenziato anche il gruppo in vista. Fino a 1100 pixel il pulsante
  «Menu» apre un elenco a sezioni con gli stessi collegamenti ai gruppi e
  il download. Su telefono il pulsante ha l’icona a tre linee.
- La **home** si apre sul cartellino 07 dello spot. Si può scaricare
  il programma o guardare il film nella lingua scelta. I tre passaggi del
  progetto mostrano come impostare, numerare e disporre trenta cartellini.
  Puoi scaricare il cartellino 07 o la serie da 01 a 30. Seguono esempi per
  materiale, una panoramica a scelta delle funzioni, un percorso interattivo
  espandibile, le domande frequenti e un invito a contribuire.
- **Video** ospita il collegamento allo spot nella lingua corrente, una
  copertina locale, i disegni da scaricare e la registrazione dell’assistente.
  La pagina non carica il player di YouTube. Non inserire collegamenti a
  filmati destinati a rimanere riservati.
- **Galleria progetti** mostra il contenuto vettoriale dei file scaricabili
  e conduce alla funzione associata a ogni disegno.
- **Job e pagine** spiega come organizzare il progetto con livelli, note e
  pagine separate per lavoro.
- Ogni **pagina di area** ha un indice dei gruppi che resta sotto la barra
  in alto. Le dimostrazioni sono locali. I comandi si aprono singolarmente,
  tutti insieme nel gruppo o direttamente tramite un indirizzo con frammento.
- Accanto al palco della **storia** della home c’è un pulsante per passo:
  segna il passo in corso e ci porta con un clic.
- Il pulsante «Ingrandisci» apre la **schermata** nella pagina. Il comando
  `1:1` permette di leggere i dettagli e scorrere l’immagine anche sul
  telefono. Esc richiude la vista.
- Le **domande frequenti** si aprono con un clic o da tastiera.
- **Download** raggruppa i pacchetti per piattaforma. La pagina può
  suggerire il sistema del computer e lascia all’utente la scelta
  dell’architettura quando ci sono più alternative. Senza JavaScript tutti
  i collegamenti sono disponibili. Le istruzioni per la prima prova si
  trovano accanto al cartellino e nella sezione del rosone.
- **Il progetto** presenta le origini di SparkLine, architettura e prove,
  sistemi, macchine, formati, riservatezza, licenza e come contribuire.
  Il rosone è lo stesso della pagina Download nella lingua scelta.
- I collegamenti principali sono pulsanti. Nel piè di pagina sono testuali
  e raggruppati per argomento. Le frecce indicano destinazione o download.
- Fogli di stile, script e schermate sono richiamati con un contrassegno
  del loro contenuto (`style.css?v=…`): quando un file cambia il browser lo
  riscarica, senza mostrare la versione vecchia tenuta in memoria.

Il sito pubblicato descrive le funzioni della versione disponibile. Le diciture
di anteprima e lo stato delle prove restano nella bozza locale.
Evita righelli, coordinate o altre imitazioni dell’interfaccia. L’audit esterno
(`research/sito-audit-esterno-2026-12-08.md` nel programma) li ha trovati
d’ostacolo alla lettura.

### Regole di scrittura

I testi dicono che cosa fa una funzione e a che cosa serve, con le parole
dell’interfaccia. Niente slogan, niente frasi che valgono per qualunque
programma, niente regole interne di progetto presentate come vantaggi. Ogni
affermazione su macchine, formati, rete e servizi va verificata nel
repository prima di scriverla. I termini fissi sono elencati in testa a
`content/it/areas.toml` e a `content/en/areas.toml`.

## Dove si cambia cosa

| Cosa | Dove |
| --- | --- |
| Menu in alto | `[[menu]]` in `content/<lingua>/site.toml`, `menu` e, dove serve, `nav_title` di ogni area in `areas.toml` |
| Icone dei menu | `MENU_STROKES` in `build.py`, indicizzate dalla scena o dalla voce di navigazione |
| Apertura della home, pulsanti, fatti | `[home]` e `[[home.fact]]` in `content/<lingua>/site.toml` |
| Spot, immagini social e marchio della chiusura | `[home]` e `static/img/studio/` |
| Esempio dei cartellini e materiali | `[home.sample]`, `[[home.sample.phase]]` e `[home.gallery]` |
| Passi della storia e frasi scritte dallo script | `[[home.step]]` e `[home.strings]` |
| Punti di forza con schermata | `[[home.highlight]]` |
| Scelte di progetto, domande frequenti | `[[home.principle]]`, `[[home.faq]]` |
| Invito a collaborare sulla home | `[home.open]` e `[[home.open.item]]` |
| Etichette dentro le illustrazioni delle aree | `[scenes]` in `content/<lingua>/site.toml` |
| Download, Il progetto, pagina non trovata | `[download]`, `[status]`, `[missing]` |
| Architettura e test | `[status.block.architecture]` in ogni `site.toml`, dati comuni in `content/verification.toml` |
| Indirizzi del repository, dei rilasci e delle segnalazioni | `REPO` e `TAG` in `release.py` |
| Aree, gruppi e funzioni | `content/<lingua>/areas.toml` |
| Colori dei due temi, caratteri, spaziature | `static/style.css`, `static/studio.css` |
| Progetti, Video, dimostrazioni, presentazione e selettore dei pacchetti | `content/<lingua>/studio.toml`, `showcase.py`, `static/studio.js` |
| Tema, menu, ingrandimento delle schermate, indice delle pagine di area, copia dei comandi, scintille | `static/chrome.js` |
| Scatola interattiva e luce dell’apertura | `static/story.js` per la scatola e `.hero-art` in `static/style.css` per il riflesso |
| Illustrazioni delle pagine di area | `static/scenes.js` |
| Schermate del programma | `static/img/screens/<lingua>/<tema>/`, rifatte da `tools/screens.py` |
| Immagini di dettaglio delle funzioni | `image` e `alt` della funzione in `areas.toml`; elenco e ritagli in `details()` di `tools/screens.py` |
| Disegni dimostrativi delle schermate | `tools/demo_project.py` |
| Struttura delle pagine e lingue | `build.py` |
| Dominio di GitHub Pages e indirizzi della guida | `SITE_DOMAIN` in `release.py` |

Gli script non contengono testo da leggere: `build.py` passa loro le frasi
dei file TOML in un blocco JSON, così una nuova lingua non richiede di
toccarli. Le frasi fra parentesi graffe, come `{count}`, sono segnaposto
riempiti dallo script o dal generatore; `{revision}` è il contenuto di
`APP_REVISION`. Le etichette di `[scenes]` stanno su un disegno largo
200 mm: vanno tenute brevi, circa venti caratteri.

Nei pulsanti e nei collegamenti dei file TOML `href` può essere un
indirizzo, un’ancora della pagina oppure uno dei nomi `@download`,
`@features`, `@status`, `@source`, `@releases`, `@issues`. Un nome può
portare un’ancora, come `@status#collabora`. I pulsanti `@get:` usano le
chiavi di piattaforma di `release.py`.

In `[[home.step]]` `links` elenca gli `slug` delle aree collegate e
`readouts` gli identificatori delle righe che `story.js` aggiorna. In
`[[home.highlight]]` `area` è lo `slug` della pagina a cui porta il
pulsante. Nei blocchi delle pagine Download e Il progetto `links` è una
riga di pulsanti piccoli, `lead` una frase in evidenza sotto il titolo e
`id` l’ancora del blocco. Quando più di tre blocchi hanno un `id` la
pagina mostra in alto il loro indice, con `short` come etichetta al posto
del titolo.

### Architettura e test

L’approfondimento fa parte della pagina «Il progetto». L’indice porta a
`#architettura-e-test` in italiano e `#architecture-and-tests` in inglese.
Conservare le vecchie ancore di motore e prestazioni nei due sottotitoli.
Il rosone mostra uno schema dei passaggi e non richiede risorse esterne.

Aggiorna `content/verification.toml` solo dai resoconti relativi alla
versione indicata. I conteggi della beta 764 provengono dalla roadmap
dell’app del 10 dicembre 2026, commit `1c98471c`. Riguardano la suite Rust
dell’app e del motore e, separatamente, gli script. Non sommare prove
ripetute, facoltative, verifiche su altre piattaforme o prove del sito.
Gli esempi si riferiscono a `hidden_layer_roundtrips_without_changing_source_export_or_artwork`
in `src/project_storage.rs` e a `test_archive_rejects_payload_or_gzip_checksum_mismatch`
in `scripts/test_linux_packaging.py` dello stesso commit.
Le due prove del controller simulato sono quelle della revisione 489.
Aggiornare `APP_REVISION` da solo non deve attribuire questi numeri a
una nuova versione.

### Aree e gruppi

`areas.toml` contiene un `[[area]]` per pagina, nell’ordine dei menu. Ogni
area dichiara il suo `menu`, la `scene` della testata (una chiave di
`static/scenes.js` o di `showcase.play`) e i suoi `[[area.group]]`. Un gruppo ha un `id`, che è
l’ancora usata dai menu, un titolo, una frase e le funzioni; se ha `image`,
la schermata compare sopra l’elenco e `alt` ne è descrizione e didascalia.
Anche una funzione può avere `image` e `alt`: è la sua immagine di
dettaglio, mostrata piccola sotto la descrizione e ingrandita con un clic.
Le due lingue devono dichiararla sulla stessa funzione.

Per una dimostrazione breve usa invece `steps`, con una voce per passaggio
e i campi `image`, `label` e `alt`. Segui l’esempio di **Duplica avanzato**.
Mantieni gli stessi nomi di immagine e lo stesso ordine in entrambe le
lingue. La didascalia descrive il cambiamento visibile. La dimostrazione
parte solo su richiesta. Senza JavaScript i passaggi rimangono in sequenza
con il collegamento al fotogramma originale.

Nella bozza per la prossima versione, `since` indica la prima build che
contiene il comportamento descritto. Se supera `APP_REVISION`, la ricerca
e la scheda riportano «In sviluppo». Prima di pubblicare, controlla che
tutte le funzioni annunciate siano nella versione distribuita e verifica
le note sul formato dei progetti. Mantieni separato il controllo interno
delle prove dell’operatore.

Una funzione che è uno strumento o un comando può dire anche come si usa:

- `keys` è la scorciatoia, scritta accanto al nome come tasto;
- `how` spiega il gesto: clic, trascinamento, tasti da tenere premuti,
  campi numerici;
- `after` dice che cosa si può ancora cambiare a oggetto creato.

Le etichette di `how` e `after` («Come si usa», «Dopo») stanno in
`[features]` di `site.toml`. Tutte le aree usano lo stesso elenco di comandi
espandibili con immagini originali ingrandibili. L’attributo storico `cards`
non cambia più il formato. La ricerca mantiene gli indirizzi `#cmd-…`.

`pending = true` segna una funzione consegnata ma non ancora provata
dall’operatore. Le pagine non lo mostrano; serve come controllo prima di
pubblicare:

```sh
python3 build.py --pending
```

Per controllare un’illustrazione su un fotogramma fisso aggiungi `?t=` con
un valore fra 0 e 1 all’indirizzo, per esempio
`http://localhost:4173/funzioni/disegnare/?t=0.7`.

## Lingue

Il sito esiste in italiano e in inglese, le lingue dell’applicazione.
`LANGS` in `build.py` le elenca: la prima sta alla radice del sito, le altre
sotto `/<lingua>/` (l’inglese sotto `/en/`). Ogni lingua ha la sua cartella
`content/<lingua>/` con `site.toml`, `studio.toml` e `areas.toml`, e traduce anche gli
indirizzi: `[paths]`, lo `slug` delle aree e l’`id` dei gruppi.

Le pagine si corrispondono per posizione: tutte le lingue tengono le stesse
aree e gli stessi gruppi nello stesso ordine, e la generazione fallisce se
la struttura differisce. `scene` e `image` sono identificatori interni e
restano uguali in tutte le lingue. `pending` si legge solo dalla prima
lingua.

Le pagine dichiarano le traduzioni con `hreflang` e l’indirizzo canonico.
`build.py` ricava `SITE_URL` e il file `public/CNAME` dallo stesso
`SITE_DOMAIN`. Il controllo prima della pubblicazione verifica anche il dominio.
È importante mantenere il file perché `tools/pages.sh` sostituisce il contenuto
del ramo `gh-pages` con quello di `public/`.

Per aggiungere una lingua: copia `content/it/` in `content/<lingua>/`,
traduci, aggiungi la sigla a `LANGS` in `build.py` e a `LANGUAGES` in
`tools/screens.py`, poi rifai le schermate. Una lingua che l’applicazione
non ha può riusare le schermate inglesi copiandone la cartella.

## File del laboratorio

I file pronti per il sito sono in `static/examples`. Per rigenerare gli
otto esempi aggiuntivi serve il progetto originale `Luna.spark` dello spot
e il font Roboto Regular del programma indicato da `SPARKLINE_APP`.
La normale generazione del sito è indipendente da questi sorgenti.

```sh
python3 -B tools/film_examples.py /percorso/privato/Luna.spark
python3 -B -m unittest test_showcase
```

Il generatore ricostruisce i cartellini dal disegno, elimina riferimenti
esterni e cronologia e incorpora solo il carattere del programma. Per la
serie conserva 30 gruppi numerati, senza il modello dinamico che li ha
generati. Sono esercizi. Nella serie, nelle lettere e nel profilo la
potenza è zero. La beta 770 esclude quei livelli dal calcolo dei percorsi.
Nel cartellino singolo c’è un valore dimostrativo per consentire
l’Anteprima. Anche il rosone originale contiene impostazioni di esempio.
Nessuno di questi file è un profilo per una macchina reale.

Per riprendere `preview-room.jpg`, apri il singolo cartellino nella copia
isolata, mostra Anteprima a fine percorso con colori per livello e togli
la spunta da Spostamenti. Acquisisci con il ponte e usa `screens.jpeg` per
la conversione e la verifica dei metadati in entrambe le lingue e i temi.
La schermata `preview.jpg` della guida mantiene la vista degli spostamenti.

Per il QR usa `python3 tools/screens.py pose light it qr`. Inserisci
`https://sparkline.studio` in italiano o `https://sparkline.studio/en/`
in inglese. Attiva «Testo leggibile» e «Usa il contenuto del codice»,
poi togli il fuoco dal campo e usa `python3 tools/screens.py keep light it qr`.
Ripeti per le due lingue e i due temi. La conversione con `publish` ricava
anche i due dettagli. Le acquisizioni automatiche saltano questa schermata
per evitare di sostituirla con il solo prefisso dell’indirizzo.

## Schermate

Le immagini in `static/img/screens/<lingua>/<tema>/` sono fotogrammi veri
dell’applicazione, 1440 × 900 per le schermate intere, in JPEG. Le tre
schermate dei cartellini in `static/img/studio/` conservano invece il tema
chiaro e l’interfaccia italiana dello spot. La versione inglese lo segnala.
Le schermate del catalogo hanno la variante scura e quella chiara e
il foglio di stile mostra quella del tema in uso e il browser non scarica
l’altra, perché un’immagine nascosta con caricamento differito non viene
richiesta.

Per la bozza delle novità fino alla 792, le immagini `d-studio-*` sono
fotogrammi della 792 isolata, anche per i comandi già presenti nella 783.
Sono indipendenti dalla serie ordinaria di `screens.py all`. Per rifarle
usa la copia dedicata, lo stesso tema e la stessa lingua della pagina,
poi ritaglia con `screens.cut`. Acquisisci le tre posizioni di Duplica,
lo sviluppo del dodecaedro a 0, 60 e 100%, l’ordine automatico con i due
esempi di distanza e i tre criteri di attesa sul profilo virtuale.
Per le automazioni usa l’indirizzo riservato `example.invalid` senza
premere il pulsante di prova reale. Verifica ciascuna immagine anche
ingrandita e controlla le quattro combinazioni di tema e lingua.

Le schermate ordinarie mostrano disegni dimostrativi,
generati da `tools/demo_project.py` come veri file di progetto `.spark`.
Ogni scena mette in luce una famiglia di funzioni:

| Scena | Disegno | Schermate |
| --- | --- | --- |
| `bottega` | Foglio di compensato con orologio, targa, sottobicchieri, ingranaggio, portachiavi e foto, su quattro livelli | Finestra principale, livelli, anteprima e le finestre senza una scena propria |
| `rosone` | Rosone traforato nato da tre segni ripetuti attorno a un centro | Motivo lungo percorso, effetti |
| `alfabeto` | Un set di lettere di legno | Nesting |
| `meccanismo` | Tre ruote ingranate, la loro piastra, una staffa a pettine, una camma | Operazioni booleane, misura |
| `skyline` | Una città su tre piani sovrapposti | Offset, allinea e distribuisci |
| `puzzle` | Una foto da incidere e tagliare a tessere, con la retinatura già scelta | Immagine |
| `forme` | Le forme di base, con un rettangolo nativo | Forme |
| `insegna` | Tre targhette vuote, su cui i pannelli posano il loro disegno | Testo, codice QR |
| `targhette` | Dodici targhette a lati condivisi, con l’ottimizzazione dei percorsi attiva | Ordine dei percorsi |
| `tool-<strumento>` | Un foglio 120 × 80 per ciascuno dei 19 strumenti di disegno (`TOOLS` in `demo_project.py`): il risultato dello strumento, con i punti di clic numerati e le linee di costruzione | Immagini di dettaglio della pagina «Disegnare» |
| `nodi` | Una sagoma chiusa e due tracciati aperti, senza numeri né guide | Immagini in posa dello strumento Modifica nodi |
| `tratti` | Un cerchio e un’asola sovrapposti, un’asta che si ferma prima di una linea di limite, due tratti aperti | Immagini in posa di forbici, ritaglia contorni, accorcia o estendi, menu del clic destro |
| `copie` | Una stellina con spazio attorno e una curva aperta | Immagini in posa di serie lineare e circolare, copie lungo percorso, offset collegato |
| `ordine` | Un progetto di tre Job, uno per materiale, con sei pagine in tutto e le note di ogni Job: riusa i fogli delle altre scene | Vista d’insieme di Job e pagine, impostazioni di pagina e di Job |

Il ponte sa inquadrare solo la pagina attiva. Per la vista d’insieme
`screens.py` la inquadra in una finestra piccola e poi allarga la finestra:
lo zoom resta quello e compaiono le pagine accanto e i Job sotto, come dopo
aver allontanato la vista a mano.

Le scritte sono contorni ricavati dal carattere Roboto distribuito con
l’applicazione; la foto è disegnata dallo script. Nessun file
dell’applicazione viene modificato.

`tools/screens.py` rifà le schermate guidando una copia privata
dell’applicazione («SparkLine Site Shots», con identità, impostazioni e
cartella proprie) attraverso il ponte diagnostico della skill
`sparkline-ui`. La copia di sviluppo condivisa e la copia di prova
dell’operatore non vengono toccate.

```sh
python3 tools/screens.py setup
```

```sh
python3 tools/screens.py all
```

```sh
python3 tools/screens.py publish
```

```sh
python3 tools/screens.py remove
```

`setup` crea la copia privata da quella di sviluppo già compilata, oppure
da un’altra copia compilata indicata come argomento
(`screens.py setup dist/Altra-Copia.app`: viene solo letta). In
alternativa `screens.py build` la compila dai sorgenti del repository del programma:
è la via da usare quando nessuna copia compilata è alla revisione
dichiarata in `APP_REVISION`, perché le schermate devono mostrare il
programma di cui il sito parla. `all` cattura ogni schermata nei due temi e nelle due lingue in
`evidence/site-screens/<lingua>/<tema>/` del programma (qualche minuto per serie); `publish`
converte in JPEG nelle cartelle del sito; `remove` chiude e cancella la
copia privata. Per rifare solo alcune schermate:
`screens.py one dark it nesting preview`. L’elenco delle schermate, con la
scena e i comandi di ciascuna, è la funzione `screens()` dello script. Una
schermata rifiutata viene ritentata una volta da capo. Il generatore legge
la misura di ogni immagine dal file.

Durante la conversione lo script azzera i dati del monitor nel blocco
Apple `mmod` dei profili ICC v2 riconosciuti. Conserva la calibrazione e
i dati compressi. Prima di generare le pagine, `build.py` controlla anche
i JPEG aggiunti a mano. In presenza di dati del monitor residui o di un
profilo suddiviso o incompatibile, la generazione si ferma prima di
sostituire `public/`. Riesaminare il profilo alla fonte e controllare
anche i contenuti visibili prima di consegnare nuove immagini.

Una schermata deve mostrare la funzione in uno stato sensato: niente
finestre vuote, messaggi d’errore, caricamenti in corso o risultati a zero.
Le nuove prove con IA usano esclusivamente Codex CLI nella copia privata
con disegni dimostrativi. Il profilo di prova conserva una sola connessione
`chat-codex`, di tipo `codex_cli`, con eseguibile `codex`, senza endpoint
o argomenti aggiuntivi. I due strumenti verificano il profilo prima di
ogni invio e interrompono la cattura se non corrisponde. Le immagini e i
filmati esistenti conservano la provenienza delle riprese originali.

Le catture `chat`, `d-chat-turn` e `d-chat-input` inviano ciascuna la
richiesta `CHAT_REQUEST` con il disegno `insegna`. Una serie completa nelle
due lingue e nei due temi può quindi avviare dodici richieste, oltre agli
eventuali nuovi tentativi. Per il filmato, `tools/assistant_film.py` usa le
due richieste di `tools/assistant_film.json` per lingua e tema. Usare una
cartella nuova o vuota per i fotogrammi. Una sessione precedente resta
intatta anche se il profilo non supera il controllo. Riguardare
le risposte prima di usare le catture. La generazione delle pagine e
`python3 -B -m unittest discover` funzionano senza collegarsi alla chat.

Le immagini di dettaglio, con il nome che comincia per `d-`, mostrano una
funzione sola. Sono tagli degli stessi fotogrammi: `details()` elenca per
ciascuna la scena, i comandi e il rettangolo da tenere, in punti della
finestra (x, y, larghezza, altezza; la finestra è 1440 × 900). `all` e
`one` le catturano come le altre; `publish` le ritaglia dal fotogramma
intero e le riduce a 1280 pixel sul lato lungo, quindi per correggere un
rettangolo basta ripubblicare. Le finestre di dialogo sono centrate e
possono essere più larghe in una lingua che nell’altra: dopo una cattura
nuova si riguarda il taglio in tutte e due. Un dettaglio che non mostra
bene la funzione si toglie dall’elenco; `publish` ignora le sue catture
rimaste in `evidence/`, ma il JPEG già pubblicato va cancellato a mano.

Un dettaglio può dichiarare una finestra più piccola della solita, come
ultimo valore della sua riga: il rettangolo si misura allora in punti di
quella finestra, e senza rettangolo si tiene la finestra intera. Lo fanno
le immagini degli strumenti di disegno (`tool_detail()`), di due tipi:

- rettangolo, triangolo, poligono, esagono e ottagono mostrano lo
  strumento in uso, in una finestra 780 × 520: il pulsante acceso nella
  barra, la forma sul foglio, il pannello con le misure e il suggerimento
  in basso. Il ponte diagnostico arma lo strumento solo per queste forme
  (`live_shape`, su un rettangolo nativo o su un poligono regolare);
- gli altri quattordici strumenti mostrano il risultato sul foglio, tagliato
  da una finestra 960 × 640. I punti blu numerati e le linee verdi non sono
  un’aggiunta sull’immagine: sono oggetti del disegno dimostrativo, su due
  livelli propri, e segnano dove si fa clic e in che ordine. Il testo della
  pagina non deve presentarli come qualcosa che il programma disegna.

Lo stato «in uso» di questi quattordici strumenti non è fotografato.

Alcune immagini chiedono un clic, un trascinamento o un tasto veri, che il
ponte diagnostico non sa dare: lo strumento Modifica nodi, la riapertura di
un disegno con il doppio clic, «Sposta oggetti». Sono le immagini in posa,
elencate in `POSED` di `tools/screens.py` con la scena, il gesto in parole
e il rettangolo da tenere. Il ponte apre la scena e prende il fotogramma;
nel mezzo qualcuno mette la finestra in posa, a mano o con un agente che
ha il controllo dello schermo:

```sh
python3 tools/screens.py pose dark it nodi
```

```sh
python3 tools/screens.py keep dark it d-node-join
```

`pose` avvia la copia privata sulla scena in una finestra 1000 × 860;
`keep` cattura la finestra com’è, menu aperti e anteprime comprese (non il
puntatore). `all` e `one` saltano queste immagini; `publish` le ritaglia
come le altre. Si rifanno quindi a mano, una serie alla volta: dodici pose
per serie. La scena `nodi` tiene tre tracciati pensati per i comandi dei
nodi: una sagoma chiusa con angoli e un nodo morbido, e due tracciati
aperti con le estremità affacciate, da unire o da estendere. La polilinea
di `tool-polyline` è salvata come disegno, così il doppio clic la riapre.
`node-tool` e `d-node-select` sono due tagli della stessa posa, catturata
due volte.

La pagina «Modificare e combinare» ne aggiunge otto per serie, sulle scene
`tratti` e `copie`: forbici, ritaglia contorni, accorcia o estendi, menu del
clic destro, serie lineare, serie circolare, copie lungo percorso, offset
collegato. I comandi si aprono dal menu Oggetti della barra di sistema; più
oggetti si scelgono trascinando un riquadro che li contenga per intero. In
inglese il menu «Object» sta più a sinistra di «Oggetti»: le posizioni dei
clic vanno misurate una volta per lingua. In «Ritaglia contorni» il tratto
si evidenzia solo sul tracciato scelto per primo. I valori usati per la posa
sono scritti accanto a ogni voce di `POSED`.

La pagina «Preparare la lavorazione» ne aggiunge due per serie: `d-bridges`
sulla scena `tratti` (asola selezionata, Oggetti → Percorsi → Ponticelli
manuali…, due clic sul lato inferiore) e `d-materials` sulla scena `bottega`
(scheda Materiali, divisore del pannello trascinato in basso, prima ricetta
selezionata). La scheda Materiali è vuota finché la copia privata non ha una
libreria: va creata una volta da «Gestisci materiali…» con «Nuovo…» e
«Salva dal livello…», e resta nelle impostazioni della copia fino a
`remove`. I tre tagli dell’Anteprima hanno i rettangoli misurati come se la
finestra fosse larga 1440 punti, perché è la larghezza per cui `publish`
divide.

La pagina «Macchina» ne aggiunge cinque per serie sulla scena `bottega`,
tutte sul simulatore integrato: `d-console`, `d-diagnostics`, `d-run`,
`d-jog`, `d-frame`. Dopo `pose` il simulatore si collega dal ponte
(`open_dialog`, `machine_connection`, sezione `simulator`) e l’Anteprima si
prepara e si chiude dal ponte (`preview`, `close_preview`), perché il
Contorno la richiede e perché chiudendola a mano un’altra applicazione può
passare in primo piano. La scheda Lavorazione va fotografata prima dei
movimenti manuali: dopo, mostra un avviso rosso. In inglese i pulsanti delle
interrogazioni della Console hanno larghezze diverse: lo stesso clic invia
Offsets invece di Modalità.

Le pose della pagina «Testo, codici e simboli» partono dalla scena `copie`:
si crea un testo (famiglia Testo della barra a sinistra, «Crea testo…», un
clic sul foglio, la scritta, altezza 6 mm, Applica). Un riquadro di
selezione sul foglio può spostare la vista: la selezione si imposta dal
ponte con `open_dialog` `about` e `select` con gli identificatori (2 la
curva, 3 il testo), poi si chiude la finestra. Con testo e curva
selezionati «Testo su percorso…» dà `d-text-path`; con il solo testo
«Testo in serie…» dà `d-series` (due righe scritte, riga 2 scelta) e, dopo
Disposizione → Griglia sulle pagine → Controlla tutta la serie,
`d-series-check`. Ogni finestra si chiude con Annulla.

La schermata `live` non viene da un lavoro in esecuzione: il ponte
diagnostico apre la finestra «Lavoro in diretta» sul piano del disegno
dimostrativo, fermo a una frazione del percorso. Nessun programma viene
inviato e nessuna macchina è coinvolta; tempi e posizione sono quelli del
campione.

Un disegno dimostrativo si prova da solo così:

```sh
python3 tools/demo_project.py /tmp/rosone.spark --scene rosone --lang it
```

L’icona è `static/img/icon.png`, copia di `assets/icons/SparkLine.png` del
programma: va ricopiata a mano se quella cambia. `APP_REVISION` va
aggiornato a ogni rilascio con il valore di `BUILD_REVISION` del programma.

## Pubblicazione

Il sito segue la versione pubblica. Prima di pubblicare controlla le due lingue,
la distinta e il commit indicato nelle ricevute di compilazione. Il sito
mostra il tag esatto dei sorgenti e i pacchetti manuali. Gli aggiornamenti
sono verificati separatamente. La verifica online usa solo dati pubblici.

```sh
python3 build.py --pending
python3 -B -m unittest discover
python3 tools/check-public-release.py
```

Dopo aver inviato main e solo su istruzione del manutentore, `tools/pages.sh`
verifica la release e aggiunge il sito generato a gh-pages senza riscrivere
la cronologia. Per lo sviluppo locale basta la generazione offline.

## Archivio delle prove precedenti alla beta 770

Le sezioni successive registrano esperimenti storici. Il [registro precedente](https://github.com/FerX/sparkline-studio-site/blob/a8b8583bf7a47961b7c9b403a3f5e905dd04a76b/README.md) conserva le vecchie procedure. Per i controlli di
rilascio correnti usa le istruzioni della sezione precedente.

### Verifica della ricerca nelle due lingue

Il 12 dicembre 2026 Chrome ha mostrato «Nessun risultato» cercando
«Duplicate» nella pagina italiana precedente. Dopo la correzione, 360
schede per lingua sono raggiungibili dal catalogo e ciascuna si trova
sia col nome italiano sia con quello inglese. Verificate 1.440 ricerche,
720 destinazioni uniche nelle 11 aree per lingua, tasti Freccia giù, Tab,
Esc e Invio e il caso senza risultati. Indice statico aperto con la
tastiera bloccando gli script. A 1280 × 860 e a 375 × 812 nell’emulazione
mobile nessuno scorrimento orizzontale nelle pagine provate, nessun errore
della pagina o risposta HTTP di errore.

Dalla home di ciascuna lingua è stato scaricato il rispettivo documento.
I byte coincidono con gli esempi locali. Nell’app di sviluppo 766 isolata
su macOS ARM64 i due rosoni mostrano ciascuno 54 oggetti e 11.474 movimenti.
Verificati collegamento al simulatore integrato, anteprima, avvio, pausa,
posizione al 65 per cento, ripresa, seconda pausa e disconnessione. Attivati
i pulsanti della finestra nativa tramite accessibilità di macOS.
In ogni percorso stessa identità del piano durante la riproduzione,
documento invariato, nessun dispositivo fisico.

Anche gli strumenti per le dimostrazioni devono funzionare da un’altra
cartella. Risolvere gli script vicini rispetto al file di avvio, senza
percorsi personali. Controllare i sorgenti degli strumenti nel test del
catalogo senza avviare catture, sessioni o richieste ai fornitori.
