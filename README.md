# Zer0patch / PS5
Catalogo di patch per gioco offline. Non contiene giochi, PKG, eseguibili né software di iniezione.

## Anteprima
Richiede Python 3, senza dipendenze. Esegui `python3 build.py` (Windows: `py build.py`) e apri `dist/index.html`. Puoi anche aprire `anteprima/index.html` dal pacchetto, oppure eseguire `python3 -m http.server 8765 -d dist` e visitare `http://localhost:8765/`.

## Pubblicazione su GitHub Pages
1. Solo quando hai accesso in scrittura a un repository che controlli, carica **il contenuto di questa cartella repo** sul branch **main**. Se il repository ha già dei file, fai un backup o usa un branch e una PR: non cancellare la cronologia. Per un branch predefinito diverso, aggiorna il filtro in `.github/workflows/pages.yml`.
2. Nelle impostazioni del repository vai in **Pages → Build and deployment → Source → GitHub Actions**. Avvia il workflow **Deploy Zer0patch** (anche manualmente nella scheda Actions, se necessario).
3. Per l'indirizzo effettivo, apri il deployment nella scheda Actions o le impostazioni Pages. Il workflow pubblica soltanto `dist/`. Il source `privato/` non fa parte del repository.

## Pannello (da tenere sul tuo PC, non caricare su GitHub)
Apri `privato/pannello.html` dal pacchetto originale, preferibilmente con un profilo browser pulito e senza estensioni non fidate. Indica il repository e il branch. Crea un [token GitHub fine-grained](https://github.com/settings/personal-access-tokens) con scadenza breve, limitato a quel solo repository e con **Contents: Read and write**. Non incollarlo in chat e non inserirlo nel codice o in un commit. Il pannello lo usa solo per chiamate all’API GitHub e lo dimentica alla chiusura o alla disconnessione. Il pannello non crea repo, non installa workflow e non aggira le protezioni del branch.

Per aggiungere un gioco: **Nuovo gioco → importa il JSON → metti la cover → Salva voce nel catalogo → Salva su GitHub**. Il commit cambia `src/catalog.json`; il workflow genera automaticamente una pagina e un JSON scaricabile per ogni gioco. Puoi cambiare anche i link X e Ko-fi. Usa copertine autorizzate; i crediti delle immagini di partenza sono nelle rispettive schede. Il pannello limita il catalogo a 950 kB per mantenere l’uso della Contents API semplice; per librerie grandi conviene in seguito separare le immagini in file.

### Versioni
Gli ID e le versioni indicati sono quelli dichiarati nei JSON. Il generatore conserva i dati dei file senza modificare i cheat. Il sito non garantisce il funzionamento delle patch in gioco.
