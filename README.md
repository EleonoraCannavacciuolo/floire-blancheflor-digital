# *Floire et Blancheflor* : une archive numérique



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

`python build.py --check` vérifie, sans rien modifier, que les pages publiées correspondent bien aux sources. Elle vérifie aussi que les polices du site contiennent tous les caractères employés. Cette vérification est aussi exécutée automatiquement par GitHub à chaque modification (onglet *Actions*).

### L'édition interprétative vient du fichier LaTeX

Pour la première version, la source de l'édition interprétative est le fichier LaTeX `files_tex/EdSinottica.tex` (une colonne `paracol` par manuscrit : `\testoV`, `\testoB`, `\testoA`). Le script `tex2tei.py` en tire le `<body>` de `files_xml/A_normalised.xml`, `B_normalised.xml` et `V_normalised.xml` (l'en-tête TEI de ces fichiers est conservé) ainsi que l'alignement du mode synoptique, `docs/alignment.json` : les vers qui se trouvent sur la même ligne dans le fichier LaTeX sont alignés, les lignes vides `\\` comptent comme des vers absents, les lignes `\\%footnote`, qui ne font que laisser de la place aux notes d'une autre colonne, ne comptent pas.

Il suffit donc de modifier le fichier LaTeX et de l'envoyer sur GitHub : l'action *Rebuild from the LaTeX edition* lance `tex2tei.py` puis `build.py` et enregistre elle-même les fichiers TEI et les pages régénérés. Il ne faut donc pas modifier à la main le `<body>` de ces trois fichiers TEI, qui serait écrasé. Les notes (`\footnote`) sont gardées dans le TEI (`<note>`) mais ne sont pas affichées sur le site.

En local :

```
python tex2tei.py            # LaTeX → TEI et alignement
python tex2tei.py --report   # signale aussi les endroits où une colonne semble décalée d'une ou deux lignes
python build.py              # TEI → HTML
```

Si le fichier LaTeX contient une commande que le script ne connaît pas, il s'arrête en indiquant le numéro de ligne, et rien n'est modifié.

### Polices

Le site utilise la police Junicode (Peter S. Baker, licence SIL Open Font License 1.1). Les fichiers complets sont dans `fonts/` ; `python build.py` en tire des copies allégées au format WOFF2 dans `docs/fonts/`, qui ne gardent que les alphabets latins, les signes diacritiques, les lettres médiévales et tous les caractères présents dans les fichiers TEI. Si un nouveau caractère spécial apparaît dans le TEI, il suffit de relancer `python build.py`.

## Licence

[![CC BY 4.0][cc-by-image]][cc-by]

 ## Pour citer ce projet

Eleonora Cannavacciuolo, *'Floire et Blancheflor' : une archive numérique*, Genève, Université de Genève.

```bibtex
@misc{digFB,
  author={Cannavacciuolo, Eleonora},
  title={'Floire et Blancheflor' : une archive numérique},
  address={Genève},
  publisher={Université de Genève},
  url={https://eleonoracannavacciuolo.github.io/floire-blancheflor-digital},
}
```

[cc-by]: http://creativecommons.org/licenses/by/4.0/
[cc-by-image]: https://i.creativecommons.org/l/by/4.0/88x31.png
    
    
