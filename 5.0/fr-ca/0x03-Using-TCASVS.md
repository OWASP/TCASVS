# Utilisation de la norme TCASVS

## Niveaux de vérification de la sécurité des applications clients lourds

La norme TCASVS définit trois niveaux de vérification de la sécurité fondés sur la priorisation des risques, chaque niveau augmentant en profondeur et en rigueur. Conformément à la philosophie de la norme OWASP ASVS 5.0, les niveaux sont attribués principalement en équilibrant **la réduction du risque par rapport à l'effort d'implémentation**, plutôt qu'en imposant une méthode d'évaluation particulière ou des règles rigides liées uniquement aux catégories de données. Les organisations devraient débuter au Niveau 1 afin d'établir un premier socle critique de défense, puis progresser vers les niveaux supérieurs selon l'exposition aux menaces, la maturité technique et les attentes des utilisateurs.

### Méthodologie de vérification et illusion de la testabilité

Les normes de vérification antérieures assimilaient souvent le Niveau 1 à des essais externes en « boîte noire » ou limités à l'analyse binaire, réservant la revue du code source et de l'architecture au Niveau 2 et au-delà. En pratique, la facilité d'un essai en boîte noire constitue un mauvais indicateur de l'impact réel sur la sécurité : certains des contrôles les plus déterminants (tels que la modélisation des menaces, l'intégrité de la chaîne de compilation ou le chargement sécuritaire des bibliothèques) ne peuvent pas être vérifiés de façon fiable par la seule inspection binaire en boîte noire, tandis qu'une approche purement boîte noire sans documentation ni accès au code source s'avère plus lente et laisse passer des faiblesses systémiques.

Les niveaux de la norme TCASVS définissent donc **quels contrôles de sécurité sont priorisés**, et non le degré d'opacité imposé à l'évaluateur. Aux trois niveaux, les organisations et les vérificateurs sont fortement encouragés à adopter une **vérification hybride** — combinant la revue de l'architecture et de la documentation, l'inspection du code source et des configurations de compilation, l'outillage automatisé ainsi que les essais dynamiques et binaires — afin d'obtenir une assurance précise et reproductible.

### TCASVS Niveau 1 — Socle de première ligne

Le Niveau 1 représente le point de départ essentiel et la défense minimale de première ligne que toute application client lourd devrait atteindre, en maintenant un seuil d'adoption réaliste tout en neutralisant les risques très probables sur le poste client qui exigent peu de conditions préalables pour être exploités : identifiants codés en dur, absence de TLS ou de validation des certificats, atténuations binaires désactivées (ASLR, DEP), chargement non sécuritaire de DLL ou de bibliothèques, mises à jour automatiques non signées, ainsi qu'injections ou traitement non sécuritaire des fichiers et des canaux IPC.

Le Niveau 1 ne se limite pas aux contrôles vérifiables en boîte noire sur le binaire ; une vérification efficace du Niveau 1 peut s'appuyer sur la documentation d'architecture, les configurations de compilation, le code source et les essais à l'exécution.

### TCASVS Niveau 2 — Standard

Le Niveau 2 constitue la cible que la majorité des applications clients lourds devraient viser. Il s'appuie sur le Niveau 1 pour couvrir des scénarios d'attaque plus vastes, plus complexes ou à étapes multiples propres aux clients lourds, notamment la modélisation structurée des menaces accompagnée de diagrammes de flux de données, l'hygiène des secrets dans les dépôts sources et les pipelines de compilation, la séparation des privilèges et le confinement en bac à sable, l'épinglage de certificat, l'authentification des communications IPC, la protection de la mémoire non paginable, l'intégration d'analyses SAST et de tests à données aléatoires (fuzzing) au cycle de développement, ainsi que la dérivation sécuritaire des clés et la gestion des nonces.

### TCASVS Niveau 3 — Avancé

Le Niveau 3 s'adresse aux applications exigeant le plus haut degré d'assurance de sécurité — en particulier celles déployées dans des environnements locaux hostiles où le système d'exploitation du poste, les processus co-résidents ou l'utilisateur local ne peuvent pas être considérés comme fiables, ou lorsque des attaques ciblées menées par des adversaires qualifiés entraîneraient de graves conséquences (contrôle d'infrastructures essentielles, négociation financière de grande valeur, charges de travail réglementées à haute assurance, systèmes antitriche ou gestion des droits numériques [DRM]).

Le Niveau 3 ajoute des contrôles exigeants de défense en profondeur, incluant l'isolation matérielle des clés (TPM, Secure Enclave, HSM), les atténuations d'exploitation assistées par le matériel (CET, PAC/BTI), les autovérifications d'intégrité à l'exécution et la détection du débogage, le fuzzing guidé par la couverture de code, ainsi que la gestion d'un inventaire cryptographique.

### Choix du niveau cible

Plutôt que d'appliquer une formule rigide, les organisations devraient évaluer leur modèle de menaces, les capacités de leurs adversaires, leur environnement opérationnel et leur maturité d'ingénierie afin de retenir le niveau cible adapté à leur produit — et peuvent intégrer sélectivement certains contrôles de niveau supérieur (par exemple le stockage matériel des clés ou l'intégrité IPC) à une feuille de route L1 ou L2 lorsque les risques propres au produit le justifient.

## Application de la norme

### Pour les équipes de développement

Utilisez les exigences TCASVS comme critères d'acceptation de sécurité tout au long du développement :

1. Déterminez votre niveau cible selon le profil de risque de l'application.
2. Consultez les exigences des chapitres pertinents lors de la conception et de l'implémentation.
3. Implémentez les exigences sous forme de contrôles de sécurité vérifiables.
4. Rédigez des cas d'essai validant le respect de chaque exigence.

### Pour les évaluateurs de sécurité

Utilisez la norme TCASVS comme cadre d'évaluation :

1. Délimitez la portée de l'évaluation selon le niveau approprié.
2. Utilisez les exigences des chapitres comme cas d'essai.
3. Documentez les constats en référence aux identifiants d'exigences précis.
4. Présentez les écarts observés par rapport au niveau cible.

### Pour les organisations

Utilisez la norme TCASVS comme outil de gouvernance :

1. Définissez le niveau cible dans les politiques de sécurité internes.
2. Intégrez la conformité TCASVS aux évaluations des fournisseurs et aux processus d'approvisionnement.
3. Suivez l'évolution de la conformité dans le temps comme indicateur de maturité.
4. Appuyez-vous sur les écarts entre l'état actuel et le niveau cible pour prioriser les investissements en sécurité.

## Portée

La norme TCASVS couvre les exigences de sécurité propres aux applications clients lourds — logiciels qui s'exécutent localement sur des postes terminaux contrôlés par l'utilisateur. Cela comprend notamment :

- Les applications de bureau (Windows, macOS, Linux)
- Les applications natives installées localement
- Les applications client-serveur dont le client s'exécute hors d'un navigateur
- Les applications bâties sur des cadriciels tels qu'Electron, Qt, WPF, WinForms, Swing et équivalents
- Les jeux vidéo et applications multimédias
- Les outils d'entreprise et logiciels de bureautique ou d'ingénierie

La norme TCASVS **ne couvre pas** :

- La sécurité des API côté serveur (voir [OWASP ASVS](https://github.com/OWASP/ASVS))
- Les applications mobiles (voir [OWASP MASVS](https://github.com/OWASP/owasp-masvs))
- Les applications Web exécutées dans un navigateur (voir OWASP ASVS)
- Les micrologiciels IdO / IoT (couverts par des normes spécialisées)

Lorsque des clients lourds communiquent avec des services dorsaux, la norme TCASVS couvre l'implémentation côté client de ces communications. La sécurité côté serveur doit être vérifiée indépendamment à l'aide de la norme ASVS.
