Je doit etre capable de mettre en place une problematique (de prediction) qui repond sans ambiguiter a ces questions:
    - Ma population : quelles games, quels tournois?
    - Unité : une ligne = une game ou une series?
    - Cible : qu'est ce que je prédit exactement ?
    - Ce que je compare : draft seul ? draft en plus du niveau des équipes ? Que veut dire "impact" ?
    - Role du Fearless : comment le numéro de la game intervient-il ? Variable du modele ? Decoupe de donner pour l'analyse ?


Question piste 1 : Que rapport en plus l'aspect drafting, a la prediction du vainqueur d'une serie en fearless.
Ce que je vois comme problem dans cette question qui est pas mal comme base, mais:
    - En plus de quoi concraitement? 
        - Niveau d'equipe ? 
        - Le coté ?
        - comment on mesure le gain, selon quel metric, c'est pas super claire encore en lisant ma question comme ca.
    - Vue que je passe de game a série comme ligne, ca complexifie les choses, donc est ce contraitement un bon choix?
        - qu'elle draft j'utilise pour predire ? Je me place ou dans la série et pourquoi ?
        - Et biensur je ne pas utiliser tout les games de la série, cela impliquera que je connais deja l'etat de la series (serrée ou pas).
        - En plus, la game sur laquel on se base dans la series consiste des etudes different, par example perdant de game 1, c'est souvant lui quoi choisi sont coté dans la game 2, donc reposer notre etude sur game 2 n'aura pas le meme impact que sur game 1 de la série (il me semble dans tout les cas). On peux pas prendre que game 1 car ca elimine tout l'aspect Fearless qui m'interesse.
        + Solution possible c'est de ce placer entre game, mais c'est donc nettement plus complexe.

Piste plus correct: Que rapport en plus du connaissance des equipes qui joue, l'aspect drafting a la prediction du vainqueur d'une partie (La premiere dans une series)
- j'elimine donc l'etude de plusieurs game en format FEARLESS pour le moment, mais possiblement y revenir dessus plus tard (la premiere partie reste quand meme une partie essentielle a étudier dans le contexte de la série en Fearless):
Faut donc quand meme garder en compte:
    - Game 1 de BO1 n'a pas du tout le meme sense que dans un context BO3 ou BO5. Des champions peuvent etre garder pour plus tard.
    - Faut donc que je me mes d'accord sur le format de la série, qui est une variable poser a l'avance, par rapport a la longueur réelle de la série, qui est une fuite de donnée.
- Il manque a ma question encore: 1- la population, 2- la forme de la "connaissance des equipes", 3- le metrique du "gain".


Piste encore corriger:
Dans le contexte des tournois clef de haut niveau (sur plusieurs patch d'un meme année), que rapport le drafing en plus comme information qui nous permettre de predire le vainqueur de la premiere partie de la série (B03 ou B05), par rapport a juste ce baser sur les deux equipes qui joue et leur niveau (pour moi logiquement deduis par region et joeur clef dans l'equipe, a voir comment je modalise cela).
- hmmm, je trouve c'est un peux mieux mais region c'est un peu bizarre a inclure, car si on regarde un partie en LCK, c'est forcement deux equipe coréenes qui joue, aucune information en plus.
- Qui décide qui est un joueur clef ? Pas top. Plus logique de passer par le resultat passer d'un equipe pour comme evaluation de son niveau.
- La metrique de mesure manque encore.

Donc la question peut rester tel quel, mais c'est des decision methodologique qui doivent etre definie:
- tournoi clés de haut niveau;
- modelisation du niveau des equipes, ou plutot d'un region qui semble etre plus stable;
- métrique de comparaison pour la prediction; La precision ne suffira pas seul, et faudrait valider des hypothese.
- gestion de patchs (pas a ignorer) : faudrait voir dans les analyses descriptive ce que donne la répartition des picks par role et
par patch.

# Cleaning process phase 1
- can start by obvious cleaning 
    - missing key values in rows;

# Cleaning process phase 2
- Apres avoir les clean les donner, sour les conditions que j'ai definie, je me trouve juste avec :
853 games en tier 1 qui sont completement valide et passe tout mes besoin, et donc son totalement legitime pour notre etude, mais
par contre que 59 games pour les internationaux, c'est tres peux et ne pourrait pas etre etudier a part, par contre ces games me 
servirait surtout a comparer le niveau des regions entre elles.

# 
