# V5 Cryptographie

## Objectif de contrôle

Veiller à ce que l'application client lourd implémente la cryptographie conformément aux meilleures pratiques actuelles de l'industrie. Cela comprend l'utilisation d'algorithmes et de protocoles approuvés, la gestion sécuritaire des clés tout au long de leur cycle de vie, la génération de valeurs aléatoires cryptographiquement robustes et l'établissement de canaux de transport sécurisés. Les contrôles cryptographiques doivent assurer la confidentialité, l'intégrité et l'authenticité des données tant au repos qu'en transit, tout en conservant l'agilité nécessaire pour gérer l'obsolescence des algorithmes et la rotation des clés sans exiger une recompilation complète de l'application.

## V5.1 Politique et inventaire cryptographiques

Une politique cryptographique documentée et un inventaire exhaustif constituent les fondations de la gestion du risque cryptographique dans les applications clients lourds. Sans visibilité sur les algorithmes, clés et certificats utilisés, les organisations ne peuvent pas évaluer leur exposition lorsque de nouvelles faiblesses sont découvertes.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V5.1.1 | Vérifier qu'il existe une politique documentée de gestion des clés cryptographiques couvrant la génération, la distribution, le stockage, la rotation et la révocation des clés, conformément à une norme reconnue telle que NIST SP 800-57. | 2 | New |
| V5.1.2 | Vérifier qu'un inventaire cryptographique est tenu à jour pour l'ensemble des clés, algorithmes et certificats utilisés par le client lourd, y compris ceux intégrés au binaire ou aux fichiers de configuration. | 3 | New |

## V5.2 Implémentation cryptographique sécuritaire

L'implémentation correcte des primitives cryptographiques est tout aussi déterminante que le choix des algorithmes. Les modes de défaillance, la sélection des bibliothèques et la souplesse architecturale déterminent si la cryptographie procure une protection réelle ou un faux sentiment de sécurité.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V5.2.1 | Vérifier que tous les modules cryptographiques échouent de manière sécuritaire et que les erreurs sont traitées sans exposer l'application à des vulnérabilités telles que les attaques par oracle de remplissage (Padding Oracle). | 2 | TASVS |
| V5.2.2 | Vérifier que des algorithmes, modes opératoires et bibliothèques cryptographiques validés par l'industrie ou approuvés par les autorités gouvernementales sont utilisés plutôt que des implémentations cryptographiques maison. | 2 | TASVS |
| V5.2.3 | Vérifier que l'application est conçue avec une agilité cryptographique permettant de reconfigurer ou de mettre à niveau les algorithmes, longueurs de clés et modes opératoires sans nécessiter une recompilation complète de l'application. | 2 | New |

## V5.3 Algorithmes et protocoles de chiffrement

Les clients lourds doivent proscrire les primitives cryptographiques obsolètes et imposer des seuils minimaux de robustesse. Le choix des algorithmes et des modes opératoires détermine directement la sécurité effective des mécanismes de protection des données.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V5.3.1 | Vérifier que le client lourd n'utilise aucun protocole ou algorithme cryptographique largement considéré comme obsolète ou non sécuritaire (p. ex. DES, 3DES, RC4, MD5, ou SHA-1 pour la signature). | 1 | TASVS |
| V5.3.2 | Vérifier que seuls des algorithmes de chiffrement approuvés et des modes de chiffrement authentifié (p. ex. AES-GCM, ChaCha20-Poly1305) sont utilisés, et qu'aucun mode par blocs non sécuritaire (p. ex. ECB) ni schéma de remplissage faible (p. ex. PKCS#1 v1.5) n'est employé. | 1 | New |
| V5.3.3 | Vérifier que toutes les primitives cryptographiques offrent un niveau de sécurité minimal de 128 bits selon l'algorithme, la taille de clé et la configuration retenus. | 2 | New |
| V5.3.4 | Vérifier que les nonces, vecteurs d'initialisation (IV) et autres valeurs cryptographiques à usage unique ne sont jamais réutilisés avec une même clé de chiffrement d'une opération ou d'un redémarrage de l'application à l'autre, et qu'ils sont générés selon une méthode appropriée à l'algorithme utilisé. | 2 | New |

## V5.4 Valeurs aléatoires

Les clients lourds génèrent fréquemment des valeurs aléatoires pour les jetons de session, les nonces, les vecteurs d'initialisation et le matériel cryptographique. Un aléa faible ou prévisible compromet la sécurité de toutes les opérations cryptographiques qui en dépendent.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V5.4.1 | Vérifier que tous les nombres et chaînes aléatoires devant être imprévisibles sont générés à l'aide d'un générateur de nombres pseudo-aléatoires cryptographiquement sûr (CSPRNG) offrant au moins 128 bits d'entropie. | 2 | TASVS |
| V5.4.2 | Vérifier que le mécanisme de génération de nombres aléatoires demeure sécuritaire sous forte sollicitation et ne se dégrade pas vers des sorties prévisibles lorsque l'entropie disponible est faible. | 3 | New |

## V5.5 Gestion et stockage des clés

Les clés cryptographiques doivent être protégées tout au long de leur cycle de vie. Les clients lourds posent des défis particuliers puisque des clés peuvent être intégrées aux binaires, enregistrées sur des systèmes de fichiers contrôlés par l'utilisateur ou conservées dans une mémoire de processus accessible à un attaquant local.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V5.5.1 | Vérifier que le client lourd ne réutilise pas une même clé cryptographique à plusieurs fins distinctes (p. ex. chiffrement et authentification). | 2 | TASVS |
| V5.5.2 | Vérifier que le client lourd ne repose pas uniquement sur un chiffrement symétrique à clés codées en dur comme seul mécanisme de protection, et que les clés ne peuvent pas être extraites du binaire. | 1 | TASVS |
| V5.5.3 | Vérifier que les clés cryptographiques stockées localement sont protégées à l'aide des mécanismes sécuritaires fournis par la plateforme (p. ex. Windows DPAPI, Trousseau macOS, trousseau du noyau Linux) plutôt que dans des fichiers en clair ou par simple obscurcissement applicatif. | 1 | New |
| V5.5.4 | Vérifier que les clés cryptographiques sont protégées en mémoire vive durant l'exécution, au moyen de techniques telles que la remise à zéro après usage, l'interdiction de mise en fichier d'échange (swap) du matériel clé ou l'isolation matérielle des clés lorsqu'elle est disponible. | 3 | New |
| V5.5.5 | Vérifier que, lorsque des clés cryptographiques sont dérivées de mots de passe, phrases secrètes ou NIP, le client lourd utilise une fonction de dérivation de clé approuvée (p. ex. Argon2id, scrypt ou PBKDF2) configurée avec un sel cryptographique unique et un facteur de travail approprié pour résister aux attaques par force brute hors ligne. | 2 | New |

## V5.6 Cryptographie de transport

Les clients lourds communiquent avec des services dorsaux sur des réseaux potentiellement hostiles. Les protections de la couche transport doivent garantir la confidentialité, l'intégrité et l'authenticité du serveur tout en prévenant les attaques par rétrogradation et le contournement de la validation des certificats.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V5.6.1 | Vérifier que la configuration TLS respecte les meilleures pratiques actuelles, incluant TLS 1.2 ou version ultérieure, des suites de chiffrement robustes et l'activation de la confidentialité persistante (Perfect Forward Secrecy). | 1 | TASVS |
| V5.6.2 | Vérifier que le client lourd valide correctement les certificats serveur — y compris la chaîne de certification, l'état de révocation et la concordance du nom d'hôte — et qu'il n'ignore jamais silencieusement les erreurs de certificat. | 1 | New |
| V5.6.3 | Vérifier que l'épinglage de certificat est implémenté pour les connexions vers des services dorsaux connus, accompagné d'un mécanisme documenté de mise à jour permettant la rotation des empreintes épinglées. | 2 | New |
| V5.6.4 | Vérifier que les binaires et mises à jour de l'application portent une signature de code, et que le client lourd valide les signatures avant d'exécuter tout code téléchargé ou d'appliquer des mises à jour. | 2 | New |

## Références

Pour plus d'information, consulter :

* [NIST SP 800-57 — Recommendation for Key Management](https://csrc.nist.gov/publications/detail/sp/800-57-part-1/rev-5/final)
* [NIST SP 800-131A — Transitioning the Use of Cryptographic Algorithms and Key Lengths](https://csrc.nist.gov/publications/detail/sp/800-131a/rev-2/final)
* [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
* [OWASP Transport Layer Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)
* [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html)
* [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
* [CWE-310 — Cryptographic Issues](https://cwe.mitre.org/data/definitions/310.html)
* [CWE-327 — Use of a Broken or Risky Cryptographic Algorithm](https://cwe.mitre.org/data/definitions/327.html)
