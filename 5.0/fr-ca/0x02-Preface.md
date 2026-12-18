# Préface

## Bienvenue dans la norme TCASVS 5.0.0

La Norme de vérification de la sécurité des applications clients lourds de l'OWASP (TCASVS) fournit un ensemble complet d'exigences de sécurité pour la conception, le développement et la mise à l'essai des applications clients lourds — logiciels de bureau, applications natives et autres programmes exécutés localement à l'extérieur du bac à sable d'un navigateur Web.

Cette norme comble l'écart entre la norme [OWASP Application Security Verification Standard (ASVS)](https://github.com/OWASP/ASVS) visant les applications Web et la norme [Mobile Application Security Verification Standard (MASVS)](https://github.com/OWASP/owasp-masvs) dédiée aux applications mobiles. Bien que ces référentiels couvrent efficacement leurs domaines respectifs, les applications clients lourds sont exposées à une combinaison distincte de menaces : elles s'exécutent sur du matériel contrôlé par l'utilisateur, interagissent directement avec les ressources du système d'exploitation local, communiquent sur des réseaux non fiables et s'exécutent souvent avec des privilèges élevés.

## Ce qui a changé depuis la norme TASVS

La version 5.0.0 de la norme TCASVS représente une refonte complète de l'ancienne norme Thick Application Security Verification Standard (TASVS). Les principaux changements comprennent :

- **Format des identifiants d'exigences** : Adoption de la numérotation ASVS (`V{chapitre}.{section}.{élément}`) en remplacement de l'ancien schéma `TASVS-{CATÉGORIE}-{groupe}.{élément}`.
- **Définitions des niveaux** : Clarification de l'applicabilité L1/L2/L3 de chaque exigence au moyen d'une colonne numérique unique `Niveau` (indiquant le niveau minimal applicable), en remplacement de l'ancienne notation par croix (`X`).
- **Traçabilité CWE** : Chaque exigence est désormais associée à un identifiant CWE.
- **Couverture élargie** : Passage de 79 exigences initiales à plus de 130 réparties en 6 chapitres, avec des ajouts majeurs couvrant la sécurité de la chaîne de compilation, la sécurité mémoire, les communications interprocessus (IPC) et l'intégrité à l'exécution.
- **Restructuration des chapitres** : Réorganisation selon les conventions de l'ASVS tout en demeurant spécifiquement adaptée aux menaces propres aux clients lourds.
- **Alignement de version** : Adoption du numéro de version `5.0.0` afin de s'aligner sur la norme OWASP ASVS 5.0.0, soulignant le partage du même format, de la même structure et de la même chaîne de publication. Cette co-numérotation constitue un choix délibéré d'harmonisation plutôt qu'une suite de versions intermédiaires entre TASVS 1.0 et la présente norme.

## Structure des chapitres

| Chapitre | Titre | Portée |
|----------|-------|--------|
| V1 | Architecture et modélisation des menaces | Modèles de menaces, architecture de sécurité, gestion de la surface d'attaque |
| V2 | Compilation, déploiement et durcissement de l'environnement | Chaîne d'approvisionnement, atténuations du compilateur, installateurs, gestion des privilèges |
| V3 | Stockage et protection des données | Classification des données, stockage sur disque, identifiants, mémoire, données temporaires |
| V4 | Qualité du code et atténuation de l'exploitation | Validation des entrées, sécurité mémoire, désérialisation, intégrité à l'exécution |
| V5 | Cryptographie | Algorithmes, gestion des clés, génération aléatoire, cryptographie de transport |
| V6 | Communications réseau | TLS, exposition de services, fuite de données, IPC, validation des licences |

## Niveaux de vérification de la sécurité

La norme TCASVS définit trois niveaux de vérification :

- **Niveau 1 (L1)** — Niveau de base approprié pour toutes les applications clients lourds. Ces exigences couvrent les faiblesses les plus courantes et les plus facilement exploitables.
- **Niveau 2 (L2)** — Sécurité standard destinée aux applications qui traitent des données sensibles ou évoluent dans des environnements à risque accru. Ce niveau intègre des mesures de défense en profondeur face à un adversaire plus expérimenté.
- **Niveau 3 (L3)** — Sécurité avancée destinée aux applications déployées dans des environnements hostiles, manipulant des données hautement sensibles ou devant résister à des attaques ciblées menées par des adversaires qualifiés disposant d'un accès physique et de capacités de rétro-ingénierie.

## Comment utiliser cette norme

La norme TCASVS peut être utilisée comme :

1. **Un guide de développement** — Les exigences orientent les décisions de conception sécuritaire dès l'architecture et l'implémentation.
2. **Une liste de vérification** — Les évaluateurs de sécurité utilisent les exigences comme cas d'essai lors des audits et tests d'intrusion.
3. **Un cahier des charges d'approvisionnement** — Les organisations intègrent la conformité TCASVS aux exigences de sécurité imposées à leurs fournisseurs logiciels.
4. **Un repère de maturité** — Les équipes évaluent leur posture actuelle par rapport aux niveaux définis et planifient leurs améliorations.

Sélectionnez le niveau cible en fonction du profil de risque de l'application, puis vérifiez que toutes les exigences de ce niveau ainsi que des niveaux inférieurs sont satisfaites.
