# V3 Stockage et protection des données

## Objectif de contrôle

Les applications clients lourds évoluent dans des environnements où le système de fichiers local, la mémoire du processus, les registres du système d'exploitation et les canaux interprocessus constituent autant de surfaces d'attaque potentielles. Contrairement aux applications serveur hébergées dans des centres de données contrôlés, les clients lourds s'exécutent sur des postes qui peuvent être partagés entre plusieurs utilisateurs, accessibles physiquement à des adversaires ou soumis à une analyse criminalistique hors ligne. Les données stockées localement — qu'elles se trouvent dans des fichiers de configuration, des bases de données, la mémoire vive ou des fichiers temporaires — sont exposées à l'extraction par des logiciels malveillants, des applications co-résidentes, des utilisateurs privilégiés ou l'inspection hors ligne d'images disque.

Veiller à ce que le client lourd classifie correctement les données sensibles, les protège au repos au moyen des mécanismes de stockage sécuritaire fournis par la plateforme, réduise au minimum leur durée d'exposition dans la mémoire du processus et procède à un nettoyage complet des données résiduelles. Les contrôles de ce chapitre couvrent l'ensemble du cycle de vie local des données : classification, stockage sur fichiers et configurations, gestion des identifiants, protection de la mémoire et hygiène des données temporaires.

## V3.1 Classification des données et politiques de conservation

Une protection efficace des données commence par une compréhension claire des données manipulées par l'application et de leur niveau de sensibilité. Sans politiques explicites de classification et de conservation, les équipes de développement ne peuvent pas choisir de façon éclairée les mécanismes de stockage et de protection appropriés. Cette section s'assure que les données sensibles sont recensées, catégorisées et assujetties à une gestion définie de leur cycle de vie — évitant ainsi l'accumulation de données non protégées au-delà de leur finalité.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V3.1.1 | Vérifier que toutes les données sensibles créées, traitées ou stockées par l'application ont été recensées et classifiées selon des niveaux de protection, et que des exigences de protection documentées existent pour chaque niveau. | 2 | TASVS |
| V3.1.2 | Vérifier qu'une politique de conservation des données est définie et appliquée, garantissant la suppression ou l'anonymisation automatique des données sensibles dès qu'elles ne sont plus nécessaires à leur finalité déclarée. | 2 | New |

## V3.2 Données sensibles dans les fichiers et la configuration

Les clients lourds enregistrent des données sur de nombreux supports locaux : binaires applicatifs, fichiers de configuration, registres du système, listes de propriétés (plists), journaux applicatifs et bases de données embarquées. Chacun de ces emplacements est lisible par les utilisateurs locaux, les outils de sauvegarde et les outils d'investigation numérique à moins d'être explicitement protégé, tandis que les secrets codés en dur sont aisément extractibles par analyse statique. Cette section garantit qu'aucune donnée sensible n'est exposée en clair dans un fichier local ou un magasin de configuration.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V3.2.1 | Vérifier que les binaires, fichiers de configuration et fichiers de données de l'application ne contiennent aucun identifiant, chaîne de connexion, clé d'API ou autre secret en clair. | 1 | TASVS |
| V3.2.2 | Vérifier que les entrées de registre, listes de propriétés (plists) et autres magasins de configuration du système d'exploitation ne contiennent aucun identifiant, chaîne de connexion, clé d'API ou autre secret en clair. | 1 | TASVS |
| V3.2.3 | Vérifier que les journaux de l'application ne consignent ni ne conservent de données sensibles, notamment des renseignements personnels (PII), identifiants, jetons de session ou chaînes de connexion vers des ressources internes ou externes. | 1 | TASVS |
| V3.2.4 | Vérifier que les données sensibles intégrées aux binaires de l'application (telles que des clés, certificats ou paramètres de configuration codés en dur) ne peuvent pas être découvertes par une simple analyse statique ou extraction de chaînes de caractères. | 1 | TASVS |
| V3.2.5 | Vérifier que les bases de données locales (SQLite, LevelDB, Realm, etc.) contenant des données sensibles sont stockées dans des répertoires protégés dotés de permissions restrictives sur le système de fichiers et utilisent, lorsque pris en charge, un chiffrement au niveau de la base de données. | 1 | New |
| V3.2.6 | Vérifier que les fonctionnalités applicatives de sauvegarde ou d'exportation excluent ou chiffrent les données sensibles, et que les fichiers de sauvegarde sont enregistrés avec des permissions restrictives. | 2 | New |

## V3.3 Stockage des identifiants et des secrets

Les identifiants, jetons et clés cryptographiques exigent une protection plus robuste que les données applicatives courantes. Les clients lourds doivent s'appuyer sur les mécanismes de stockage sécuritaire fournis par le système d'exploitation plutôt que d'implémenter des solutions maison généralement plus fragiles et moins éprouvées. Sur les systèmes multi-utilisateurs, des secrets stockés de manière non sécuritaire deviennent accessibles aux autres comptes locaux ou aux logiciels malveillants s'exécutant au même niveau de privilèges. Cette section veille à ce que tout le matériel d'authentification et les clés sensibles soient protégés par les primitives de sécurité de la plateforme.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V3.3.1 | Vérifier que les jetons d'authentification et identifiants de session sont stockés au moyen des mécanismes de stockage sécuritaire du système d'exploitation (p. ex. Gestionnaire d'identification Windows, Trousseau macOS, Secret Service sous Linux) et ne sont accessibles ni aux autres applications ni aux utilisateurs moins privilégiés. | 1 | TASVS |
| V3.3.2 | Vérifier que les données réglementées de nature personnelle, médicale ou financière sont chiffrées au repos à l'aide d'algorithmes et de pratiques de gestion des clés approuvés, en conformité avec les réglementations applicables en matière de protection des données (p. ex. LPRPDE / Loi 25, RGPD, HIPAA, PCI DSS). | 1 | TASVS |
| V3.3.3 | Vérifier que l'application utilise les API de stockage d'identifiants fournies par le système d'exploitation (p. ex. Windows DPAPI, Trousseau macOS, libsecret sous Linux) pour la persistance des secrets, plutôt que des mécanismes personnalisés ou en clair. | 1 | New |
| V3.3.4 | Vérifier que les clés cryptographiques stockées localement sont protégées par des magasins de clés matériels lorsqu'ils sont disponibles (p. ex. TPM, Secure Enclave, API de magasin de clés de la plateforme) et ne sont pas exportables en clair. | 3 | New |

## V3.4 Protection de la mémoire

La mémoire vive d'un processus constitue une cible de choix pour un attaquant disposant d'un accès local. Les données sensibles qui demeurent en mémoire après leur utilisation peuvent être récupérées par vidage mémoire, attachement d'un débogueur, analyse du fichier d'échange ou collecte de vidages sur incident. Sur les postes partagés, le contenu du presse-papiers est également accessible à l'ensemble des applications de la session. Cette section veille à réduire au minimum la durée de présence des données sensibles en mémoire et à prévenir toute fuite par les canaux adjacents tels que le fichier d'échange, le presse-papiers et les vidages sur incident.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V3.4.1 | Vérifier que l'application ne conserve pas les données sensibles dans la mémoire du processus plus longtemps que nécessaire, et que les zones mémoire contenant des secrets sont explicitement remises à zéro ou écrasées immédiatement après usage. | 2 | TASVS |
| V3.4.2 | Vérifier que l'application marque les pages mémoire contenant des données sensibles comme non paginables (p. ex. VirtualLock sous Windows, mlock sous Linux) afin d'empêcher l'écriture des secrets dans le fichier d'échange (swap/pagefile). | 2 | New |
| V3.4.3 | Vérifier que l'application empêche l'exposition de données sensibles par l'intermédiaire du presse-papiers, soit en vidant le presse-papiers après un court délai, soit en désactivant la copie sur les champs sensibles. | 2 | New |
| V3.4.4 | Vérifier que les fichiers de vidage sur incident (crash dumps et core dumps) générés par l'application ne contiennent aucune donnée sensible, ou que leur génération est configurée pour exclure les régions mémoire sensibles. | 2 | New |

## V3.5 Données temporaires et résiduelles

Les clients lourds créent fréquemment des fichiers temporaires à des fins de mise en cache, d'échange interprocessus ou de traitement intermédiaire. Ces fichiers persistent sur le disque après la fin du processus et peuvent être récupérés par d'autres utilisateurs, des logiciels malveillants ou des outils d'analyse criminalistique. Les répertoires temporaires partagés du système sont particulièrement risqués puisqu'ils sont accessibles en lecture et en écriture à tous les utilisateurs locaux, exposant l'application aux attaques par liens symboliques et au vol de données. Cette section s'assure que l'application gère ses données temporaires de manière sécuritaire et ne laisse aucun résidu sensible après la déconnexion ou la désinstallation.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V3.5.1 | Vérifier que l'application supprime les fichiers temporaires contenant des données sensibles immédiatement après usage, en recourant à une suppression sécuritaire lorsque le système d'exploitation la prend en charge. | 1 | New |
| V3.5.2 | Vérifier que les fichiers temporaires sont créés dans des répertoires propres à l'application dotés de permissions restrictives, et non dans des répertoires temporaires système partagés accessibles aux autres utilisateurs. | 1 | New |
| V3.5.3 | Vérifier que l'application effectue un nettoyage sécuritaire de toutes les données sensibles stockées localement (y compris les identifiants mis en cache, les jetons et l'état de session) lors de la déconnexion de l'utilisateur ou de la désinstallation de l'application. | 1 | New |
| V3.5.4 | Vérifier que l'échange interprocessus de données sensibles entre les composants de l'application emprunte des canaux authentifiés et chiffrés plutôt que des fichiers partagés lisibles par tous ou des variables d'environnement. | 2 | New |

## Références

- [OWASP Credential Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Storage_Cheat_Sheet.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Microsoft DPAPI Documentation](https://learn.microsoft.com/en-us/windows/win32/seccng/cng-dpapi)
- [Apple Keychain Services](https://developer.apple.com/documentation/security/keychain_services)
