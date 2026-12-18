# V1 Architecture et modélisation des menaces

## Objectif de contrôle

Les applications clients lourds évoluent dans des environnements particulièrement hostiles : elles s'exécutent sur du matériel contrôlé par les utilisateurs finaux, communiquent sur des réseaux non fiables, interagissent directement avec les ressources du système d'exploitation local et s'exécutent souvent avec des privilèges élevés. Contrairement aux applications Web confinées dans le bac à sable d'un navigateur, les clients lourds exposent une surface d'attaque vaste et hétérogène couvrant les systèmes de fichiers locaux, les communications interprocessus (IPC), les interfaces du noyau et les points de terminaison réseau. Sans un modèle de menaces structuré et une architecture de sécurité délibérée, les équipes ne peuvent ni recenser, ni prioriser, ni atténuer méthodiquement les risques propres à ce mode de déploiement. Ce chapitre veille à ce que les applications clients lourds intègrent la sécurité dès la conception architecturale, que les menaces soient recensées et suivies tout au long du cycle de développement, et que l'ensemble de la surface d'attaque — y compris les vecteurs propres au poste client tels que l'altération binaire, la manipulation de la mémoire et l'élévation de privilèges — soit documenté et maîtrisé.

## V1.1 Documentation du modèle de menaces

Un modèle de menaces n'est utile que s'il est documenté, accessible et suffisamment précis pour orienter les décisions de sécurité. Pour les applications clients lourds, les modèles de menaces doivent couvrir des surfaces d'attaque absentes des architectures purement serveur : le stockage local, les mécanismes IPC, les interactions avec le système d'exploitation et le fait que les attaquants disposent d'un accès physique complet au binaire client. Ces exigences garantissent l'existence de modèles de menaces adaptés au niveau de risque de l'application et couvrant toute l'étendue du déploiement d'un client lourd.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V1.1.1 | Vérifier qu'un modèle de menaces existe pour l'application client lourd et qu'il identifie au minimum les points d'entrée, les actifs, les frontières de confiance et les menaces de haut niveau touchant les surfaces d'attaque côté client, côté serveur, réseau et locales. | 1 | TASVS |
| V1.1.2 | Vérifier qu'un modèle de menaces détaillé est tenu à jour pour l'application en production, comprenant des diagrammes de flux de données, une classification des menaces STRIDE (ou équivalente) pour chaque composant, ainsi que des scénarios de menaces cotés selon le risque et assortis de mesures d'atténuation documentées. | 2 | TASVS |
| V1.1.3 | Vérifier que la portée du modèle de menaces inclut explicitement l'ensemble des composants côté serveur, des dépendances tierces, des intégrations de services infonuagiques (API, fournisseurs OIDC, stockage de fichiers) et des canaux de communication entre le client et le serveur. | 2 | TASVS |
| V1.1.4 | Vérifier que les artéfacts du modèle de menaces sont conservés dans le dépôt de code source aux côtés du code applicatif, gérés en versions et révisables dans le cadre du processus habituel de gestion des changements. | 2 | TASVS |
| V1.1.5 | Vérifier que le modèle de menaces documente toutes les frontières de confiance de l'application, y compris celles entre les composants en mode utilisateur et en mode noyau, entre les processus de niveaux de privilèges distincts, ainsi qu'entre l'application cliente et les services dorsaux. | 2 | New |
| V1.1.6 | Vérifier que les diagrammes de flux de données identifient tous les chemins par lesquels des données sensibles (identifiants, jetons, renseignements personnels [PII], données d'affaires critiques) franchissent des frontières de confiance, et documentent les mécanismes de protection appliqués à chaque franchissement. | 2 | New |

## V1.2 Processus de modélisation des menaces

Élaborer ponctuellement un modèle de menaces puis l'archiver n'apporte que peu de valeur durable. Les applications clients lourds évoluent rapidement : les nouvelles fonctionnalités exposent de nouveaux canaux IPC, les mises à jour de dépendances élargissent la surface d'attaque et les changements architecturaux déplacent les frontières de confiance. Ces exigences veillent à ce que la modélisation des menaces demeure un processus vivant intégré au cycle de développement logiciel sécuritaire, et non une simple formalité ponctuelle de conformité.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V1.2.1 | Vérifier que le processus de modélisation des menaces couvre toutes les étapes : modélisation du système (décomposition de l'architecture), recensement automatisé des menaces (assisté par outillage), recensement manuel des menaces (revue d'experts) et planification des mesures d'atténuation avec attribution de responsables. | 2 | TASVS |
| V1.2.2 | Vérifier que le modèle de menaces est révisé et mis à jour à intervalles définis ainsi que lors de tout changement architectural majeur, dans le cadre du cycle de développement logiciel sécuritaire (SSDLC) documenté de l'équipe. | 2 | TASVS |
| V1.2.3 | Vérifier que le modèle de menaces est validé par rapport à l'application implémentée en confirmant que les mesures d'atténuation documentées sont présentes et efficaces, et qu'aucune surface d'attaque non documentée n'existe. | 3 | New |
| V1.2.4 | Vérifier que les résultats de la modélisation des menaces alimentent la planification des essais de sécurité, chaque menace recensée étant associée à au moins un cas d'essai ou une activité de vérification correspondante. | 2 | New |

## V1.3 Conception de l'architecture de sécurité

Les clients lourds font face à des défis architecturaux étrangers aux applications côté serveur : ils doivent gérer la séparation des privilèges entre processus locaux, isoler les sous-systèmes d'extensions exécutant du code non fiable, protéger leurs propres mécanismes de mise à jour contre l'altération et parfois s'exécuter dans des environnements adverses où le système d'exploitation local ne peut pas être présumé fiable. Ces exigences s'assurent que la sécurité est intégrée dès la conception de l'architecture plutôt qu'ajoutée après coup.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V1.3.1 | Vérifier que la documentation d'architecture décrit le modèle de séparation des privilèges, notamment quels composants s'exécutent avec des privilèges élevés, quels mécanismes IPC les relient et comment le principe du moindre privilège est appliqué à chaque processus. | 1 | New |
| V1.3.2 | Vérifier que l'architecture documente les principes de conception sécuritaire appliqués au client lourd, notamment la défense en profondeur, la défaillance sécuritaire par défaut, la médiation complète et la simplicité des mécanismes. | 2 | New |
| V1.3.3 | Vérifier que l'architecture documente la façon dont les sous-systèmes de modules d'extension, de greffons ou de scripts sont isolés de l'application hôte, notamment les API exposées, les permissions requises et les contrôles empêchant une extension malveillante d'accéder aux fonctionnalités privilégiées. | 2 | New |
| V1.3.4 | Vérifier que l'architecture documente la conception du mécanisme de mise à jour et d'application de correctifs, y compris la chaîne de confiance servant à vérifier les mises à jour, les capacités de restauration et le traitement sécuritaire des mises à jour partielles ou échouées. | 2 | New |
| V1.3.5 | Vérifier que l'architecture documente la façon dont l'application gère son exécution dans un environnement local hostile où le système d'exploitation, les autres processus et l'utilisateur peuvent être adverses (p. ex. systèmes antitriche, DRM ou applications hautement sensibles). | 3 | New |

## V1.4 Gestion de la surface d'attaque

Les clients lourds exposent simultanément leur surface d'attaque sur plusieurs plans : chemins du système de fichiers local, clés de registre, tubes nommés, mémoire partagée, objets COM, ports réseau en écoute, connexions sortantes et vecteurs d'entrée accessibles à l'utilisateur. Contrairement aux applications serveur dont la surface d'attaque est essentiellement réseau, les clients lourds doivent résister à des attaquants locaux disposant de débogueurs, d'outils d'analyse binaire et de capacités d'injection de code dans le processus. Ces exigences garantissent que l'ensemble de la surface d'attaque est recensé, documenté et géré activement au fil de l'évolution du produit.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V1.4.1 | Vérifier que la surface d'attaque de l'application est documentée, y compris toutes les interfaces locales (chemins de fichiers, clés de registre, tubes nommés, mémoire partagée, objets COM), les interfaces réseau (ports en écoute, connexions sortantes) et les vecteurs d'entrée exposés à l'utilisateur. | 1 | New |
| V1.4.2 | Vérifier que la documentation de la surface d'attaque identifie les interfaces exposées à des appelants non authentifiés ou faiblement privilégiés, et que chacune de ces interfaces comporte des exigences documentées de validation des entrées et de contrôle d'accès. | 2 | New |
| V1.4.3 | Vérifier que le modèle de menaces couvre explicitement les vecteurs d'attaque propres aux clients lourds, notamment la rétro-ingénierie binaire, l'altération de la mémoire, l'élévation locale de privilèges, l'injection de DLL ou de dylib, l'attachement d'un débogueur et l'abus des communications interprocessus. | 1 | New |
| V1.4.4 | Vérifier que les modifications de la surface d'attaque introduites par de nouvelles fonctionnalités ou par des mises à jour de dépendances sont évaluées et que le modèle de menaces est actualisé avant la mise en production. | 2 | New |

## Références

- [OWASP Threat Modeling](https://owasp.org/www-community/Threat_Modeling)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [Microsoft STRIDE Threat Model](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)
- [OWASP Attack Surface Analysis Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Attack_Surface_Analysis_Cheat_Sheet.html)
