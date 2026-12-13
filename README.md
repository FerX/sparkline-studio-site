# Sito di presentazione

**Il sito è online: <https://ferx.github.io/sparkline-studio-site/>**

Sorgenti del sito che presenta SparkLine Studio. Il sito è statico e si
genera in locale con Python 3.11 o successivo, senza altre dipendenze.

## Due repository

Questo repository contiene solo il sito. Il programma sta nel suo, che in
locale è la cartella affiancata `SparkLine-Standalone` (un altro percorso
si indica con la variabile `SPARKLINE_APP`).

- Generare il sito non richiede il repository del programma: icona e numero
  di revisione sono qui, in `static/img/icon.png` e `APP_REVISION`.
- Rifare le schermate lo richiede: `tools/screens.py` usa la copia compilata
  del programma, il suo ponte diagnostico e il carattere dei disegni di
  prova. Le catture originali restano nella cartella `evidence/` del
  programma, esclusa da git; qui arrivano solo i JPEG pubblicati.
- Decisione, inventario delle funzioni, audit e obiettivi del sito sono per
  ora nella cartella `docs/` del repository del programma
  (`decisions/adr-presentation-site-20261207.md`,
  `research/sito-inventario-funzioni-2026-12-07.md`,
  `research/sito-audit-esterno-2026-12-08.md`, `goals/sito-*.md`).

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

- Il sito **si sfoglia**: ogni pagina è una pagina unica da scorrere, con in
  fondo l’invito alla successiva («Continua», con il nome e il contenuto
  della pagina) e il ritorno alla precedente («Indietro»), più il punto in
  cui ci si trova («Pagina 3 di 14»). L’ordine è: home, Job e pagine, le
  dieci aree di funzioni nell’ordine dei menu, Il progetto, Download. Chi
  parte dalla home e preme sempre «Continua» vede tutto; chi cerca una cosa
  precisa la sceglie dai menu. L’ordine è la funzione `tour()` di
  `build.py`.
- I **menu in alto** seguono il lavoro: Job e pagine, Disegna, Genera,
  Taglia, Assistente AI. Ogni voce della barra è un pulsante; quello della pagina in vista ha
  una riga arancione sotto. Ogni tendina elenca le aree del menu, ciascuna
  con un pulsante (nome e contenuto) e un pulsante piccolo per gruppo. Sotto
  i 1100 pixel la barra non contiene più i suoi pulsanti: passano in un
  elenco unico dietro il pulsante «Menu», con Download in evidenza.
- La **home** si apre con che cos’è il programma, per quali macchine, il
  pulsante Scarica e la schermata vera della finestra principale. Seguono
  cinque fatti, la storia di un lavoro in cinque passi su un palco fisso
  (un’illustrazione interattiva, dichiarata come tale), cinque punti di
  forza ciascuno con la sua schermata (il primo è Job e pagine), il quadro
  delle aree, tre scelte di progetto, le domande frequenti e l’invito
  finale a scaricare.
- **Job e pagine** è la prima pagina dopo la home: spiega com’è fatto un
  progetto (più Job, ciascuno con i suoi livelli, le sue note e le sue
  pagine) con la vista d’insieme vera di un progetto di tre Job.
- Ogni **pagina di area** ha titolo, sommario e una piccola illustrazione
  animata, che gira una volta e si rivede con un clic. L’indice dei gruppi
  è una barra che resta sotto quella in alto mentre si legge e segna il
  gruppo in vista; su telefono scorre di lato. Ogni gruppo ha titolo, una
  frase, la schermata a tutta larghezza con la sua didascalia (dove c’è) e
  l’elenco delle funzioni.
- Accanto al palco della **storia** della home c’è un pulsante per passo:
  segna il passo in corso e ci porta con un clic.
- Un clic su una **schermata** la ingrandisce nella pagina; Esc o un altro
  clic la chiudono. Un pulsantino «Ingrandisci» nell’angolo lo dice.
- Le **domande frequenti** sono pulsanti larghi quanto la colonna: «+» apre
  la risposta, «−» la chiude. I comandi della pagina Download hanno il
  pulsante «Copia»; se il browser rifiuta la copia restano selezionati.
- **Download** porta ai rilasci del repository e spiega pacchetto per
  sistema, simulatore, collegamento del laser e disponibilità dei sorgenti.
  **Il progetto** comprende «Architettura e test», sistemi, macchine,
  formati, rete e riservatezza, licenza e segnalazioni. Il menu Progetto
  offre anche un collegamento diretto alla sezione tecnica. I tre passi
  del rosone devono funzionare da tastiera e senza JavaScript. L’esempio
  scaricabile è lo stesso della pagina Download nella lingua scelta.
- **Ogni collegamento è un pulsante**, mai una parola sottolineata, anche
  nei menu in alto e nel piè di pagina: quello grande porta a una pagina o
  avvia un’azione, quello piccolo porta a un punto della pagina o a una
  pagina di un elenco. La freccia dice dove si va: avanti (→), indietro
  (←), più giù nella stessa pagina (↓), fuori dal sito (↗). Il pulsante
  della pagina o del punto in cui ci si trova è arancione. Fa eccezione
  solo il marchio con il nome del programma, che porta alla home. Sotto un
  dito i pulsanti piccoli diventano più alti.
- Fogli di stile, script e schermate sono richiamati con un contrassegno
  del loro contenuto (`style.css?v=…`): quando un file cambia il browser lo
  riscarica, senza mostrare la versione vecchia tenuta in memoria.

Il sito si presenta come prodotto finito: non porta etichette di anteprima,
di funzione in arrivo o di stato delle prove. Non usa righelli, coordinate
o altre imitazioni dell’interfaccia del programma: l’audit esterno
(`research/sito-audit-esterno-2026-12-08.md` nel programma) le ha trovate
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
| Menu in alto | `[[menu]]` in `content/<lingua>/site.toml`, e `menu` di ogni area |
| Apertura della home, pulsanti, fatti | `[home]` e `[[home.fact]]` in `content/<lingua>/site.toml` |
| Passi della storia e frasi scritte dallo script | `[[home.step]]` e `[home.strings]` |
| Punti di forza con schermata | `[[home.highlight]]` |
| Scelte di progetto, domande frequenti | `[[home.principle]]`, `[[home.faq]]` |
| Invito a collaborare sulla home | `[home.open]` e `[[home.open.item]]` |
| Etichette dentro le illustrazioni delle aree | `[scenes]` in `content/<lingua>/site.toml` |
| Download, Il progetto, pagina non trovata | `[download]`, `[status]`, `[missing]` |
| Architettura e test | `[status.block.architecture]` in ogni `site.toml`, dati comuni in `content/verification.toml` |
| Indirizzi del repository, dei rilasci e delle segnalazioni | `REPO` e `TAG` in `release.py` |
| Aree, gruppi e funzioni | `content/<lingua>/areas.toml` |
| Colori dei due temi, caratteri, spaziature | `static/style.css` |
| Tema, menu, ingrandimento delle schermate, indice delle pagine di area, copia dei comandi, scintille | `static/chrome.js` |
| Storia animata della home, titolo inciso dal raggio all’apertura | `static/story.js`; stile in `.engrave` e `.scan` di `static/style.css` |
| Illustrazioni delle pagine di area | `static/scenes.js` |
| Schermate del programma | `static/img/screens/<lingua>/<tema>/`, rifatte da `tools/screens.py` |
| Immagini di dettaglio delle funzioni | `image` e `alt` della funzione in `areas.toml`; elenco e ritagli in `details()` di `tools/screens.py` |
| Disegni dimostrativi delle schermate | `tools/demo_project.py` |
| Struttura delle pagine, lingue, indirizzo pubblico | `build.py` |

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
`static/scenes.js`) e i suoi `[[area.group]]`. Un gruppo ha un `id`, che è
l’ancora usata dai menu, un titolo, una frase e le funzioni; se ha `image`,
la schermata compare sopra l’elenco e `alt` ne è descrizione e didascalia.
Anche una funzione può avere `image` e `alt`: è la sua immagine di
dettaglio, mostrata piccola sotto la descrizione e ingrandita con un clic.
Le due lingue devono dichiararla sulla stessa funzione.

Una funzione che è uno strumento o un comando può dire anche come si usa:

- `keys` è la scorciatoia, scritta accanto al nome come tasto;
- `how` spiega il gesto: clic, trascinamento, tasti da tenere premuti,
  campi numerici;
- `after` dice che cosa si può ancora cambiare a oggetto creato.

Le etichette di `how` e `after` («Come si usa», «Dopo») stanno in
`[features]` di `site.toml`. Un gruppo con `cards = true` mette le sue
funzioni su due colonne, ciascuna con la sua immagine sopra il testo; sotto
gli 860 pixel la colonna è una. Senza `cards` il gruppo resta l’elenco di
sempre: oggi lo dichiarano solo quattro gruppi di «Disegnare» (forme,
cerchi ed ellissi, linee e curve, nodi), e le altre pagine di area non
cambiano aspetto. In un gruppo a schede le funzioni senza immagine vanno
in fondo e in numero pari, così nessuna riga resta spaiata.

`pending = true` segna una funzione consegnata ma non ancora provata
dall’operatore. Le pagine non lo mostrano; serve come controllo prima di
pubblicare:

```sh
python3 build.py --pending
```

Per controllare un’illustrazione su un fotogramma fisso aggiungi `?t=` con
un valore fra 0 e 1 all’indirizzo, per esempio
`http://localhost:4173/funzioni/nesting/?t=0.7`.

## Lingue

Il sito esiste in italiano e in inglese, le lingue dell’applicazione.
`LANGS` in `build.py` le elenca: la prima sta alla radice del sito, le altre
sotto `/<lingua>/` (l’inglese sotto `/en/`). Ogni lingua ha la sua cartella
`content/<lingua>/` con `site.toml` e `areas.toml`, e traduce anche gli
indirizzi: `[paths]`, lo `slug` delle aree e l’`id` dei gruppi.

Le pagine si corrispondono per posizione: tutte le lingue tengono le stesse
aree e gli stessi gruppi nello stesso ordine, e la generazione fallisce se
la struttura differisce. `scene` e `image` sono identificatori interni e
restano uguali in tutte le lingue. `pending` si legge solo dalla prima
lingua.

Le pagine dichiarano le traduzioni con `hreflang` e l’indirizzo canonico.
`SITE_URL` è configurato per GitHub Pages.

Per aggiungere una lingua: copia `content/it/` in `content/<lingua>/`,
traduci, aggiungi la sigla a `LANGS` in `build.py` e a `LANGUAGES` in
`tools/screens.py`, poi rifai le schermate. Una lingua che l’applicazione
non ha può riusare le schermate inglesi copiandone la cartella.

## Schermate

Le immagini in `static/img/screens/<lingua>/<tema>/` sono fotogrammi veri
dell’applicazione, 1440 × 900 per le schermate intere, in JPEG: una serie per ogni lingua e per
ogni tema. Ogni figura del sito contiene la variante scura e quella chiara;
il foglio di stile mostra quella del tema in uso e il browser non scarica
l’altra, perché un’immagine nascosta con caricamento differito non viene
richiesta.

Le schermate non mostrano un progetto di prova ma disegni dimostrativi,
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

`public/` non è tracciato. Il sito è pubblicato con GitHub Pages
all’indirizzo `https://ferx.github.io/sparkline-studio-site/`, dal ramo
`gh-pages` del repository `FerX/sparkline-studio-site`. Il comando

```sh
tools/pages.sh
```

ricostruisce il sito e sostituisce il ramo `gh-pages` con un solo commit che
contiene `public/`. Va lanciato solo su istruzione dell’operatore, dopo aver
salvato e inviato `main`.

Prima di pubblicare controllare i pacchetti, la lista di `build.py --pending`
e il dominio in `SITE_URL`. La pubblicazione richiede istruzioni separate.

## Regola della distribuzione bilingue del 12 dicembre 2026

Il sito segue la beta pubblicata. La revisione locale di sviluppo dell’app
non cambia i pulsanti. Le due lingue condividono la stessa distinta dei
download. Una copia della risposta pubblica di GitHub, ridotta ai nomi degli
allegati e alle loro impronte, consente il controllo anche senza rete.
Una verifica in diretta ad ogni generazione renderebbe necessaria la rete,
mentre due elenchi indipendenti di indirizzi potrebbero divergere.
La verifica pubblica resta un passo esplicito, ripetibile prima di distribuire.

Il collegamento ai sorgenti compare solo con un archivio della stessa
revisione e relativa impronta. Il README del deposito delle beta e gli
archivi automatici del tag non sono una prova della disponibilità dei sorgenti.
La generazione richiede la ricevuta locale `release-source.json` quando la
distinta include il codice. L’assenza dei sorgenti nella distinta richiede
anche l’assenza della ricevuta. I diritti e l’accesso anonimo restano due
verifiche separate. I controlli leggono i dati pubblici senza caricare file locali o pubblicare modifiche.


Per ripetere la verifica con i dati pubblici e la copia locale dei pacchetti
usare dalla radice del sito i seguenti comandi. Il terzo stampa una bozza per
il README di distribuzione in italiano e inglese. Riutilizza la stessa
distinta per i cinque pacchetti, incluso il Mac Intel, le impronte e la
disponibilità dei sorgenti. Le due guide portano alla lingua scelta.
La bozza non modifica il repository di distribuzione.

```sh
curl -fsSL "https://api.github.com/repos/FerX/sparkline-studio/releases/tags/v0.1.0-beta.$(cat APP_REVISION)" -o /tmp/sparkline-release.json
python3 -B release.py /tmp/sparkline-release.json --archives "../SparkLine-Standalone/dist/release-$(cat APP_REVISION)"
python3 -B release.py /tmp/sparkline-release.json --readme
python3 -B -m unittest discover
python3 -B build.py --pending
```

Per ogni beta aggiornare `APP_REVISION` e `release-assets.json` insieme.
Usare i nomi e le impronte SHA-256 senza il prefisso `sha256:` degli
allegati pubblicati. Il controllo rifiuta discrepanze nei nomi, indirizzi,
stato, impronte, file di verifica e revisioni. L’archivio dei sorgenti segue
il nome `SparkLine-Studio-source-<revisione>.tar.gz` con il proprio
`.sha256`. La coppia e la ricevuta coerente abilitano i pulsanti in entrambe le lingue.
Nella verifica della 764 coincidono tutti e dieci gli allegati, senza coppia
sorgente. I quattro contrassegni `pending` riflettono le consegne 763 e 764
successive alla conferma dell’operatore fino alla 762.

Verificate in Chrome le pagine Download in italiano a 1300 × 860 e in
inglese a 375 × 812. Cinque collegamenti diretti e indicazione di disponibilità
dei sorgenti in ciascuna lingua. Nessuno scorrimento orizzontale.

## Ricerca e prima prova

La lente apre il catalogo della lingua corrente. La ricerca locale confronta
il nome del comando in entrambe le lingue, scorciatoie, area, gruppo e
istruzioni della pagina, senza inviare il testo a servizi esterni. Il titolo
esatto nella lingua corrente precede la traduzione. Ogni risultato porta
alla scheda della pagina nella lingua scelta. Si abbinano le voci seguendo
l’ordine comune delle aree e dei gruppi già usato per il cambio di lingua.
Bloccare la generazione se differiscono scena, quantità, immagini o scorciatoie.
Per schede adiacenti senza immagine o scorciatoia confrontare anche i titoli.
Senza testo l’indice resta consultabile con o senza script. Freccia giù
porta al primo risultato, Tab visita i collegamenti, Esc torna al campo
vuoto, Invio sul campo apre il primo risultato della ricerca. Questo riutilizza le schede del sito
e mantiene il funzionamento sotto una sottocartella. Un filtro separato su
ogni pagina obbligherebbe a conoscere l’area in anticipo e un motore remoto
richiederebbe una connessione.

La home e la pagina Download portano alla prova del rosone nel simulatore.
I due progetti, sintetici e privi di dati dell’operatore, sono prodotti con
lo stesso generatore usato per le schermate. Per rigenerarli dal sito con
l’applicazione affiancata usare i comandi seguenti.

```sh
python3 tools/demo_project.py static/examples/rosone.spark --scene rosone --lang it
python3 tools/demo_project.py static/examples/rosette.spark --scene rosone --lang en
```

Controllo locale del 12 dicembre 2026 in Chrome, a 375 e 1280 pixel.
Da `/funzioni/#search` la ricerca di `Ctrl+D` raggiunge «Duplica». Da
`/en/features/#search`, una parola inesistente mostra il messaggio previsto,
Esc azzera il filtro e Invio su `símulátor` apre la scheda del simulatore.
Con la politica `script-src 'none'` si apre l’indice di 360 voci in entrambe
le lingue. Le risposte HTTP per i due esempi in `/download/#demo` e
`/en/download/#demo` hanno le stesse impronte dei file locali. La beta 764
legge entrambi. Nel simulatore di sviluppo 765 il rosone italiano mostra
54 oggetti e 11.474 movimenti, con la posizione portata al 65%.

Le prove in `test_catalogue.py` controllano la corrispondenza fra schede
e indice, il rifiuto delle destinazioni mancanti o doppie e il contenuto
dei due documenti. Eseguire anche `python3 -B build.py` per verificare
tutte le pagine e i file statici.


## Verificare una possibile apertura dei sorgenti

Il controllo usa un clone pulito del bundle corrispondente alla beta e il
verificatore del progetto di sviluppo. Per la 764 l’albero di partenza è
quello di `1c98471c`. Usare `scripts/build-source-bundle.py` del progetto
con quel commit. Il clone ha una sola revisione e lo stesso albero. Le
ricevute riportano tre commit distinti. Confrontare tutti gli input con
ciascun pacchetto evita di affidarsi soltanto al numero di versione.

In una cartella temporanea vuota preparare l’archivio con
`git -C "$clone" archive --format=tar HEAD | gzip -n > "$archivio"`.
Usare il nome esatto previsto nella distinta. Creare accanto il file di
controllo contenente SHA-256 e nome, senza directory. Eseguire dal sito

```sh
python3 -B review_source.py --checkout "$clone" --app ../SparkLine-Standalone \
  --archives ../SparkLine-Standalone/dist/release-764 --archive "$archivio" \
  > "$prova/release-source.json"
```

La prova confronta percorsi, modalità e byte del TAR senza estrarlo,
poi riesegue il controllo dei cinque pacchetti e degli input. Per collaudare
il passaggio in una copia temporanea del sito, aggiungere alla distinta le
due impronte prodotte, copiare la ricevuta nella radice e rigenerare il sito.
Ricontrollare le due lingue e `release.py --readme`. La prova locale resta
separata dall’abilitazione sul sito. Quest’ultima richiede autorizzazione,
verifica indipendente degli allegati pubblici e prova di download anonimo.
Una discrepanza richiede di sospendere il cambio e verificare la distinta
precedente in entrambe le lingue.

Il 12 dicembre 2026 la prova locale sui cinque pacchetti della 764 ha
confrontato 1.193 input per pacchetto e 1.448 file dell’albero `f00d718a`.
Nove prove riuscite, compresi rifiuto di file mancanti, duplicati o
alterati, permessi diversi e ricevute obsolete. Archivio e impronta sono
comparsi nelle quattro pagine Progetto e Download e nella bozza del README.
Il ripristino ha prodotto le 31 pagine iniziali identiche byte per byte.
La distinta in questo repository conserva soltanto i dieci allegati
verificati della beta. Nessuna pubblicazione della prova.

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
