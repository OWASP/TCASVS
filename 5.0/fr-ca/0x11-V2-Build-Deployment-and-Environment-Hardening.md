# V2 Compilation, déploiement et durcissement de l'environnement

## Objectif de contrôle

Veiller à ce que les applications clients lourds soient compilées, empaquetées, déployées et configurées de manière à éliminer toute surface d'attaque superflue et à tirer parti des mécanismes de sécurité offerts par la plateforme. Ce chapitre couvre l'intégrité de la chaîne d'approvisionnement, les atténuations d'exploitation au niveau du compilateur, la sécurité des mécanismes d'installation et de mise à jour, ainsi que la réduction minimale des privilèges à l'exécution.

## V2.1 Sécurité de la compilation et de la chaîne d'approvisionnement

Cette section porte sur l'intégrité du pipeline de compilation et des dépendances tierces, afin de garantir que les artéfacts de production sont fiables, épurés et traçables.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V2.1.1 | Vérifier que les processus de compilation et de déploiement de l'application sont automatisés au moyen de pipelines CI/CD dotés d'environnements de compilation protégés en intégrité et produisant des artéfacts reproductibles. | 2 | TASVS |
| V2.1.2 | Vérifier que l'application et l'ensemble de ses dépendances peuvent être redéployés à partir de scripts automatisés ou restaurés à partir de sauvegardes dans un délai de reprise documenté. | 2 | TASVS |
| V2.1.3 | Vérifier que les versions de production excluent l'ensemble des fonctionnalités superflues, du code d'exemple, de la documentation interne, des utilitaires d'essai et des configurations de développement. | 1 | TASVS |
| V2.1.4 | Vérifier que tous les composants tiers proviennent de dépôts prédéfinis, de confiance et continuellement maintenus, avec vérification de l'intégrité des artéfacts téléchargés. | 1 | TASVS |
| V2.1.5 | Vérifier qu'une nomenclature logicielle (SBOM) est tenue à jour pour toutes les bibliothèques tierces utilisées, y compris les dépendances transitives, et qu'elle est actualisée à chaque publication. | 2 | TASVS |
| V2.1.6 | Vérifier que les binaires de production ne contiennent ni symboles de débogage, ni chaînes d'erreur détaillées, ni identifiants de développement intégrés. | 1 | New |
| V2.1.7 | Vérifier que les binaires et installateurs publiés portent une signature de code associée à un certificat valide et non expiré, et que la clé de signature est protégée par un dispositif matériel (HSM ou équivalent). | 2 | New |
| V2.1.8 | Vérifier que le système de compilation est protégé contre les attaques par confusion de dépendances en épinglant les dépendances par empreintes d'intégrité et en accordant la priorité au registre privé pour les paquets internes. | 2 | New |
| V2.1.9 | Vérifier que le code source de l'application et les configurations de compilation ne contiennent aucun secret codé en dur (tel que des clés d'API, chaînes de connexion, identifiants de signature de code ou de notarisation, jetons de serveur de symboles ou identifiants de registres de paquets), et que les secrets requis à la compilation sont injectés de manière éphémère à partir d'une solution dédiée de gestion des secrets. | 2 | New |

## V2.2 Durcissement de l'environnement

Cette section couvre les atténuations d'exploitation fournies par le compilateur et le système d'exploitation qui doivent être activées dans les versions de production afin d'accroître le coût d'exploitation des corruptions mémoire.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V2.2.1 | Vérifier que les options du compilateur et de l'éditeur de liens activent toutes les atténuations d'exploitation disponibles, notamment les canaris de pile, l'aléatoirisation de la pile et la prévention de l'exécution des données, et que la compilation échoue en présence d'opérations non sécuritaires sur les pointeurs, la mémoire, les chaînes de format, les entiers ou les chaînes de caractères. | 1 | TASVS |
| V2.2.2 | Vérifier que le binaire de l'application active l'aléatoirisation de l'espace d'adressage (ASLR) en étant compilé sous forme d'exécutable indépendant de la position (PIE) doté d'une adresse de base à haute entropie. | 1 | New |
| V2.2.3 | Vérifier que la prévention de l'exécution des données (DEP/NX) est appliquée à tous les modules exécutables, empêchant l'exécution de code à partir des segments de données. | 1 | New |
| V2.2.4 | Vérifier que les protections d'intégrité du flot de contrôle (CFI) sont activées lorsqu'elles sont prises en charge par la chaîne d'outils de compilation, telles que Control Flow Guard (CFG) sous Windows ou CFI sous Clang/LLVM. | 2 | New |
| V2.2.5 | Vérifier que les atténuations d'exploitation assistées par le matériel (telles que les piles fantômes Intel CET ou ARM PAC/BTI) sont activées pour les compilations ciblant les plateformes qui les prennent en charge. | 3 | New |
| V2.2.6 | Vérifier que l'application ne désactive ni n'affaiblit les fonctionnalités de sécurité du système d'exploitation à l'exécution (p. ex. appel à SetProcessDEPPolicy pour désactiver DEP, ou marquage de pages mémoire en RWX sans justification). | 2 | New |

## V2.3 Sécurité de l'installation et des mises à jour

Cette section s'assure que les installateurs et les mécanismes de mise à jour automatique ne peuvent pas être détournés pour livrer du code altéré ou élever les privilèges au-delà du strict nécessaire.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V2.3.1 | Vérifier que l'installateur valide sa propre intégrité avant son exécution (p. ex. vérification d'une signature intégrée ou validation d'une somme de contrôle à partir d'un manifeste de confiance). | 1 | New |
| V2.3.2 | Vérifier que l'installateur ne crée pas de fichiers temporaires dotés de permissions non sécuritaires dans des répertoires accessibles en écriture à tous les utilisateurs, ou que l'intégrité de tels fichiers est vérifiée avant leur utilisation. | 1 | New |
| V2.3.3 | Vérifier que le mécanisme de mise à jour automatique de l'application valide les signatures cryptographiques des paquets de mise à jour avant de les appliquer, à l'aide d'une ancre de confiance indépendante du paquet téléchargé. | 1 | New |
| V2.3.4 | Vérifier que le mécanisme de mise à jour automatique utilise TLS avec épinglage de certificat (ou mécanisme équivalent) lors du téléchargement des mises à jour, et échoue de manière fermée si la vérification échoue. | 2 | New |
| V2.3.5 | Vérifier que l'installateur et l'application appliquent un ordre de recherche sécuritaire des DLL et ne chargent aucune bibliothèque depuis des répertoires non contrôlés ou accessibles en écriture par l'utilisateur, prévenant ainsi le chargement latéral (sideloading) et le détournement d'ordre de recherche de DLL. | 1 | New |
| V2.3.6 | Vérifier que l'élévation de privilèges de l'installateur (p. ex. invites UAC sous Windows) est restreinte aux seules opérations nécessitant des privilèges élevés, et que les processus enfants privilégiés ne sont pas exposés à des entrées non fiables. | 2 | New |

## V2.4 Gestion des privilèges et des permissions

Cette section traite de la réduction minimale des privilèges à l'exécution, de l'isolation des processus et du contrôle d'accès adéquat sur les objets du système de fichiers et d'IPC créés par l'application.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V2.4.1 | Vérifier que l'application s'exécute avec les privilèges minimaux requis par ses fonctionnalités, et que les composants privilégiés n'exposent que la surface d'interface IPC strictement nécessaire. | 1 | TASVS |
| V2.4.2 | Vérifier que l'application respecte la « Règle de 2 » : elle ne cumule jamais simultanément le traitement d'entrées non fiables, l'utilisation d'un langage sans sécurité mémoire et une exécution avec des privilèges élevés ou hors d'un bac à sable. | 1 | TASVS |
| V2.4.3 | Vérifier que les permissions du système de fichiers sont correctement restreintes sur tous les répertoires et fichiers créés, modifiés ou consultés lors de l'installation et à l'exécution, empêchant tout accès non autorisé en lecture, en écriture ou en exécution par des utilisateurs moins privilégiés. | 1 | TASVS |
| V2.4.4 | Vérifier que les services Windows ou démons système utilisés par l'application s'exécutent sous des comptes de service dédiés à privilèges minimaux, et non en tant que LocalSystem, root ou équivalent sauf justification explicite et documentée. | 2 | New |
| V2.4.5 | Vérifier que les fichiers de configuration, les clés de registre et les bases de données locales utilisés par l'application sont protégés par des listes de contrôle d'accès (ACL) restrictives empêchant toute modification par des utilisateurs non administrateurs. | 1 | New |
| V2.4.6 | Vérifier que l'application met en œuvre un confinement en bac à sable ou une isolation de processus pour les composants traitant des entrées non fiables (p. ex. analyseurs de fichiers, gestionnaires de protocoles, hôtes de modules d'extension), en limitant leur accès au système de fichiers, au réseau et aux API système. | 2 | New |
| V2.4.7 | Vérifier que les tubes nommés, segments de mémoire partagée et autres objets IPC du système d'exploitation créés par l'application utilisent des descripteurs de sécurité restrictifs empêchant la connexion ou la modification par des processus non autorisés. | 2 | New |
| V2.4.8 | Vérifier que les bascules de fonctionnalité (feature flags) et paramètres de configuration côté client ne servent pas à faire appliquer l'autorisation, les droits d'accès ou les contrôles de sécurité, que les actions privilégiées et fonctionnalités restreintes sont contrôlées à une frontière de confiance (service dorsal ou démon local privilégié), et que les indicateurs de sécurité gérés par un administrateur ne peuvent pas être contournés par des utilisateurs non privilégiés au moyen de fichiers de configuration locaux, de variables d'environnement ou d'arguments de ligne de commande. | 1 | New |

## Références

- [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS)
- [CWE/SANS Top 25](https://cwe.mitre.org/top25/)
- [Microsoft Security Development Lifecycle](https://www.microsoft.com/en-us/securityengineering/sdl)
- [NIST SP 800-218 - Secure Software Development Framework](https://csrc.nist.gov/publications/detail/sp/800-218/final)
- [SLSA Supply Chain Levels for Software Artifacts](https://slsa.dev/)
