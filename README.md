# *Floire et Blancheflor* : une archive numérique



Ce [site](https://eleonoracannavacciuolo.github.io/floire-blancheflor-digital/index.html) constitue le volet numérique d’un projet plus vaste d’édition critique des deux versions en ancien français de *Floire et Blancheflor*.
            
Le texte de la première version peut être lu à travers les trois principaux manuscrits qui nous l’ont transmis : les deux manuscrits de la Bibliothèque nationale de France, *fr*. 375 et *fr*. 1447, ainsi que le long fragment conservé à la Biblioteca Apostolica Vaticana, pal. lat. 1971. Un autre onglet est consacré au texte de la seconde version de l’histoire et au manuscrit unique qui nous l’a préservée.

Les rédactions présentes dans les manuscrits peuvent être consultées soit comme transcriptions diplomatiques, soit comme éditions interprétatives.
Les transcriptions diplomatiques sont idéalement très fidèles à la lettre du manuscrit : elles en conservent les abréviations, la segmentation graphique et la mise en page. Elles sont accompagnées  d’une indication du folio, qui renvoie, à travers un lien, directement à la numérisation du folio correspondant.
            
La modalité interprétative permet de visualiser les rédactions dans une forme modernisée et plus accessible : les abréviations sont développées, une distinction est faite entre u et v, entre i et j,
et des signes diacritiques sont introduits. Dans une seconde phase, une ponctuation sera également ajoutée. Toutefois, ces versions présentent toujours le texte fidèle à la lettre des témoins respectifs, sans 
intervention éditoriale sur le contenu, même en présence d’éventuelles erreurs du copiste. Les transcriptions n’ont aucune prétention à constituer des éditions critiques, mais se veulent simplement un 
instrument utile, organisé et consultable, réunissant des données et des matériaux d’accompagnement destinés à enrichir l’édition critique des deux versions de *Floire et Blancheflor*.
            
Grâce au mode synoptique, le site offre la possibilité de comparer les transcriptions interprétatives des trois manuscrits principaux de la version du XIIe siècle.
En cliquant sur un vers dans l’un des trois textes, les deux autres s’y alignent automatiquement, rendant possible une lecture parallèle des leçons issues des témoins. 

## Régénérer les pages HTML

Les pages des éditions dans `docs/xii/` et `docs/xiii/` sont produites à partir des fichiers TEI de `files_xml/` par les feuilles XSLT de `transformation_scripts/`. Après toute modification d'un fichier XML ou d'une feuille XSLT, il faut les régénérer :

```
pip install "saxonche~=13.1"
python build.py
```

`python build.py --check` vérifie, sans rien modifier, que les pages publiées correspondent bien aux sources. Cette vérification est aussi exécutée automatiquement par GitHub à chaque modification (onglet *Actions*).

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
    
    
