# *Floire et Blancheflor* : archive numérique



Ce [site](https://eleonoracannavacciuolo.github.io/floire-blancheflor-digital/index.html) constitue le volet numérique d’un projet plus vaste d’édition critique des deux versions en ancien français de *Floire et Blancheflor*.
            
Le texte de la première version peut être lu à travers les trois principaux manuscrits qui nous l’ont transmis : les deux manuscrits de la Bibliothèque nationale de France, *fr*. 375 et *fr*. 1447, ainsi que le long fragment conservé à la Biblioteca Apostolica Vaticana, pal. lat. 1971. Un autre onglet est consacré au texte de la seconde version de l’histoire et au manuscrit unique qui nous l’a préservée.

Les rédactions présentes dans les manuscrits peuvent être consultées soit comme transcriptions diplomatiques, soit comme éditions interprétatives.
Les transcriptions diplomatiques sont idéalement très fidèles à la lettre du manuscrit : elles en conservent les abréviations, la segmentation graphique et la mise en page. Elles sont accompagnées  d’une indication du folio, qui renvoie, à travers un lien, directement à la numérisation du folio correspondant.
            
La modalité interprétative permet de visualiser les rédactions dans une forme modernisée et plus accessible : les abréviations sont développées, une distinction est faite entre u et v, entre i et j,
et des signes diacritiques sont introduits. Dans une seconde phase, une ponctuation sera également ajoutée. Toutefois, ces versions présentent toujours le texte fidèle à la lettre des témoins respectifs, sans 
intervention éditoriale sur le contenu, même en présence d’éventuelles erreurs du copiste. Les transcriptions n’ont aucune prétention à constituer des éditions critiques, mais se veulent simplement un 
instrument utile, organisé et consultable, réunissant des données et des matériaux d’accompagnement destinés à enrichir l’édition critique des deux versions de *Floire et Blancheflor*.
            
Grâce au mode synoptique, le site offre la possibilité de comparer les transcriptions interprétatives des trois manuscrits principaux de la première version.
En cliquant sur un vers dans l’un des trois textes, les deux autres s’y alignent automatiquement, rendant possible une lecture parallèle des leçons issues des témoins. 

## Régénérer les pages HTML

Les pages des éditions dans `docs/xii/` et `docs/xiii/` sont produites à partir des fichiers TEI de `files_xml/` par les feuilles XSLT de `transformation_scripts/`. Après toute modification d'un fichier XML ou d'une feuille XSLT, il faut les régénérer :

```
pip install "saxonche~=13.1" "fonttools[woff]~=4.0"
python build.py
```

`python build.py --check` vérifie, sans rien modifier, que les pages publiées correspondent bien aux sources. Elle vérifie aussi que les polices du site contiennent tous les caractères employés. Les folios et le nombre de vers indiqués sur les fiches des manuscrits (`docs/xii.html`, `docs/xiii.html`) sont eux aussi recalculés à partir du TEI par `python build.py` et vérifiés par `--check`. De même pour les fichiers `docs/xii/A_lines.js` (etc.), qui indiquent à quel vers de l'édition interprétative appartient chaque ligne de l'édition diplomatique : le bouton « Diplomatique | Interprétative » s'en sert pour ouvrir l'autre édition au même endroit du texte (l'appariement des lignes est fait par `transformation_scripts/line_pairs.py`). Cette vérification est aussi exécutée automatiquement par GitHub à chaque modification (onglet *Actions*).

### Les éditions viennent des fichiers LaTeX

Les sources des éditions sont les fichiers LaTeX de `files_tex/`. Le script `tex2tei.py` en tire le `<body>` des fichiers TEI de `files_xml/` (l'en-tête TEI de ces fichiers est conservé) :

| Fichier LaTeX | Fichier TEI |
| --- | --- |
| `EdSinottica.tex` | `A_normalised.xml`, `B_normalised.xml`, `V_normalised.xml` et l'alignement du mode synoptique, `docs/alignment.json` |
| `testo_roman.tex` | `D_normalised.xml` |
| `375_trascrizione_diplomatica.tex` | `A_diplomatic.xml` |
| `1447_trascrizione_diplomatica.tex` | `B_diplomatic.xml` |
| `1971_trascrizione_diplomatica.tex` | `V_diplomatic.xml` |
| `19152_TrascrizioneDiplomatica.tex` | `D_diplomatic.xml` |

Il suffit donc de modifier un fichier LaTeX et de l'envoyer sur GitHub : l'action *Rebuild from the LaTeX edition* lance `tex2tei.py` puis `build.py` et enregistre elle-même les fichiers TEI et les pages régénérés. Il ne faut pas modifier à la main le `<body>` de ces fichiers TEI, qui serait écrasé.

Éditions interprétatives. Un vers par ligne, terminé par `\\` ; les macros du préambule sont développées. Dans `EdSinottica.tex` (une colonne `paracol` par manuscrit : `\testoV`, `\testoB`, `\testoA`), les vers qui se trouvent sur la même ligne sont alignés dans le mode synoptique, les lignes vides `\\` comptent comme des vers absents, les lignes `\\%footnote`, qui ne font que laisser de la place aux notes d'une autre colonne, ne comptent pas. Les notes (`\footnote`) sont gardées dans le TEI (`<note>`) mais ne sont pas affichées sur le site.

Transcriptions diplomatiques. Un environnement `paginamanoscritto` par page (`{248r}`, ou `{247v bc}` pour une partie des colonnes d'une page), `\columnbreak` entre les colonnes, une ligne du fichier par ligne du manuscrit ; les lignes qui ne contiennent que `\\` (la place d'une lettrine) ne comptent pas. Chaque macro du préambule devient une abréviation `<g ref="#abbr-nom">` qui porte le nom de la macro (`\qui` → `abbr-qui`, `\PAR` → `abbr-par`) ; pour une macro à argument (`\tit{a}`), seul le signe est dans l'abréviation. Les macros qui donnent un point souscrit (`\canc`), le signe ″ (`\invers`), § (`\parag`), † (`\crux`) ou des lettres seules (`\nt`) deviennent une lettre exponctuée, un signe de transposition, un pied-de-mouche, une croix ou une ligature ; `$\cdot$` et les points des polices MUFI deviennent une ponctuation `<pc>`, `\textsuperscript{s}` un ajout interlinéaire, `$[$...$]$` un passage gratté, `\lettrine[lines=N]{S}{ignor}` une lettrine de N lignes. La liste des abréviations du `<back>` est refaite à partir des macros employées. Quatre macros, définies dans le préambule de chaque transcription, ne servent qu'à l'édition numérique (elles s'impriment comme une lettre suscrite ou comme le texte lui-même) : `\sost[…]{\canc{z}}{s}` pour une correction (le texte barré, exponctué avec `\canc` ou gratté avec `$[$...$]$`, puis celui qui le remplace), `\agg[…]{s}` pour un ajout (options `marg`, dans la marge, et `mano`, d'une autre main, éventuellement `[marg,mano]`), `\transp{…}` pour chacun des deux passages qu'un signe de transposition `\invers` intervertit (le 1er et le 2e `\transp` du fichier vont ensemble, puis le 3e et le 4e…) et `\rubrica{…}` pour une rubrique. Le numéro des images du manuscrit numérisé se calcule à partir du premier folio (`DIPLOMATIC` dans `tex2tei.py`).

En local :

```
python tex2tei.py                               # tous les fichiers LaTeX → TEI
python tex2tei.py files_tex/testo_roman.tex     # un seul fichier
python tex2tei.py --report   # signale aussi les endroits où une colonne de EdSinottica.tex semble décalée
python build.py              # TEI → HTML
```

Si un fichier LaTeX contient une commande que le script ne connaît pas, il s'arrête en indiquant le numéro de ligne, et ce fichier TEI n'est pas modifié. Le code est dans `transformation_scripts/latex2tei/` (`interpretative.py`, `diplomatic.py`, et `latex.py` pour ce qu'ils partagent).

### Polices

Le site utilise la police Junicode (Peter S. Baker, licence SIL Open Font License 1.1). Les fichiers complets sont dans `fonts/` ; `python build.py` en tire des copies allégées au format WOFF2 dans `docs/fonts/`, qui ne gardent que les alphabets latins, les signes diacritiques, les lettres médiévales et tous les caractères présents dans les fichiers TEI. Si un nouveau caractère spécial apparaît dans le TEI, il suffit de relancer `python build.py`. Junicode sert aux textes, aux titres et à la présentation de la page d'accueil ; l'interface (menus, boutons, étiquettes, numéros de vers et de folio) utilise Source Sans 3 (Adobe, licence SIL Open Font License 1.1, voir `docs/fonts/SourceSans3-OFL.txt`), dont les fichiers WOFF2 dans `docs/fonts/` sont repris tels quels et ne sont pas régénérés par `build.py`.

## Licence

[![CC BY 4.0][cc-by-image]][cc-by]

Les transcriptions diplomatiques, les éditions interprétatives, les fichiers XML-TEI (`files_xml/`) et LaTeX (`files_tex/`), le schéma (`schema/`) et les textes du site sont publiés sous licence [Creative Commons Attribution 4.0 International][cc-by] (voir `LICENSE`).

Le code (`build.py`, `tex2tei.py`, `transformation_scripts/`, `.github/`, `docs/js/` et `docs/style.css`) est distribué sous licence MIT (voir `LICENSE-MIT`).

Les polices Junicode et Source Sans 3 restent sous leur propre licence (SIL Open Font License 1.1, voir plus haut). Les logos de l’Université de Genève et de l’Università degli Studi di Napoli Federico II appartiennent à ces institutions et ne sont couverts par aucune de ces licences. Les numérisations des manuscrits, vers lesquelles le site renvoie, appartiennent à la Bibliothèque nationale de France et à la Biblioteca Apostolica Vaticana.

## Pour citer ce projet

Eleonora Cannavacciuolo, *Floire et Blancheflor : archive numérique*, Genève, Université de Genève, 2025, https://eleonoracannavacciuolo.github.io/floire-blancheflor-digital/.

```bibtex
@misc{digFB,
  author    = {Cannavacciuolo, Eleonora},
  title     = {{Floire et Blancheflor} : archive numérique},
  address   = {Genève},
  publisher = {Université de Genève},
  year      = {2025},
  url       = {https://eleonoracannavacciuolo.github.io/floire-blancheflor-digital/},
}
```

Le fichier `CITATION.cff` contient les mêmes informations : GitHub s’en sert pour le bouton « Cite this repository ». La page d’accueil du site les reprend aussi, dans la section « Citer ce site ».

[cc-by]: https://creativecommons.org/licenses/by/4.0/deed.fr
[cc-by-image]: https://i.creativecommons.org/l/by/4.0/88x31.png
