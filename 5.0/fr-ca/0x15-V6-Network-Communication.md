# V6 Sécurité des communications réseau

## Objectif de contrôle

Les applications clients lourds communiquent fréquemment sur le réseau avec des services dorsaux, des serveurs de licences, des mécanismes de mise à jour et des API tierces. Contrairement aux applications Web où le navigateur applique d'office les politiques de sécurité du transport, les clients lourds doivent implémenter et faire respecter leurs propres contrôles réseau, ce qui les expose aux interceptions, aux attaques par rétrogradation et à l'exposition involontaire de services.

Veiller à ce que tous les canaux de communication réseau utilisés par le client lourd soient protégés contre l'écoute clandestine, l'altération et les accès non autorisés. Cela comprend l'application systématique d'un chiffrement de transport moderne, la réduction minimale de la surface d'attaque réseau, la prévention des fuites de données par canaux auxiliaires, la sécurisation des communications interprocessus locales et la protection des flux de validation de licences contre toute manipulation.

## V6.1 Sécurité de la couche transport

Les clients lourds gèrent souvent leur propre pile TLS ou s'appuient sur des bibliothèques système susceptibles d'être mal configurées. Un attaquant disposant d'un accès au réseau peut exploiter l'absence ou la faiblesse de la configuration TLS pour intercepter des identifiants, des jetons de session et des données d'affaires critiques. Cette section garantit que tous les canaux réseau imposent un chiffrement authentifié moderne sans repli vers des transports non chiffrés.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V6.1.1 | Vérifier que tous les canaux de communication réseau utilisés par le client lourd imposent TLS de façon uniforme, sans aucun repli vers un transport non chiffré. | 1 | TASVS |
| V6.1.2 | Vérifier que toutes les connexions vers les services dorsaux, serveurs de mise à jour, points de terminaison de télémétrie et API tierces imposent TLS 1.2 ou une version ultérieure sans possibilité de rétrogradation de protocole. | 1 | New |
| V6.1.3 | Vérifier que les protocoles personnalisés ou propriétaires utilisés par le client lourd sont encapsulés dans TLS ou offrent un chiffrement authentifié équivalent pour les données en transit. | 2 | New |

## V6.2 Exposition de services réseau

Les clients lourds peuvent exposer par inadvertance des interfaces de débogage, des API de modules d'extension ou des ports d'administration sur des interfaces réseau locales ou externes. Des attaquants présents sur le même réseau ou sur le poste local peuvent découvrir et exploiter ces services exposés afin d'élever leurs privilèges ou d'exécuter du code à distance. Cette section veille à réduire au minimum la surface d'attaque réseau de l'application.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V6.2.1 | Vérifier que le client lourd n'expose aucun service réseau (p. ex. interfaces de débogage, ports d'administration) sur quelque interface que ce soit, y compris localhost, sauf nécessité explicite assortie d'une authentification. | 1 | TASVS |
| V6.2.2 | Vérifier que l'application ne lie pas ses connecteurs réseau (sockets) en écoute à toutes les interfaces (0.0.0.0/::) lorsqu'une communication purement locale suffit. | 1 | New |
| V6.2.3 | Vérifier que tout service réseau exposé délibérément par le client lourd exige une authentification avant d'accepter des commandes ou des données. | 2 | New |

## V6.3 Prévention des fuites de données sur le réseau

Les clients lourds peuvent laisser fuiter des informations sensibles par des canaux non chiffrés, des paramètres d'URL, des en-têtes HTTP ou des messages d'erreur détaillés transmis sur le réseau. Comme les clients lourds ne bénéficient généralement pas de contrôles centralisés des flux sortants propres aux serveurs, il est essentiel de s'assurer qu'aucune donnée sensible ne s'échappe par des canaux réseau secondaires.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V6.3.1 | Vérifier que les jetons sensibles, clés et identifiants ne sont jamais transmis en clair ni sous des formes faiblement encodées vulnérables à une interception par attaque de l'homme du milieu (man-in-the-middle). | 1 | TASVS |
| V6.3.2 | Vérifier qu'aucune donnée sensible (identifiants, jetons, renseignements personnels [PII]) ne fuite par l'entremise des paramètres d'URL, des en-têtes HTTP Referer ou de requêtes DNS non chiffrées. | 1 | New |
| V6.3.3 | Vérifier que le trafic réseau n'expose pas en clair de métadonnées superflues ni d'informations de débogage (p. ex. noms d'hôtes internes, traces de pile, chaînes détaillées de version logicielle). | 2 | New |

## V6.4 Communications interprocessus et réseau local

Les clients lourds recourent couramment à des mécanismes IPC tels que les tubes nommés, les connecteurs Unix (Unix sockets), la mémoire partagée ou les connexions TCP sur boucle locale (loopback) pour coordonner leurs composants ou leurs modules d'extension. Des processus locaux malveillants peuvent injecter des commandes ou altérer les données transitant par des canaux IPC non protégés, particulièrement sur des postes de travail partagés ou multi-utilisateurs.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V6.4.1 | Vérifier que les canaux de communication interprocessus (tubes nommés, connecteurs Unix, mémoire partagée, TCP local) implémentent une authentification empêchant la connexion de processus locaux non autorisés. | 2 | New |
| V6.4.2 | Vérifier que les données échangées sur les canaux IPC locaux sont protégées en intégrité afin de prévenir toute altération par d'autres processus locaux s'exécutant au même niveau de privilèges. | 3 | New |

## V6.5 Communication avec le serveur de licences

De nombreux clients lourds s'appuient sur une validation réseau des licences pour contrôler l'accès et l'activation des fonctionnalités. Les attaquants ciblent fréquemment ces communications afin de contourner les restrictions par rejeu de messages, manipulation des réponses ou abus du mode hors ligne. Cette section veille à ce que les flux réseau liés aux licences résistent à l'altération et au contournement.

| # | Description | Niveau | Source |
|---|-------------|:------:|--------|
| V6.5.1 | Vérifier que les communications de validation de licences s'effectuent sur des canaux authentifiés et chiffrés et intègrent une protection contre le rejeu (p. ex. nonces ou horodatages). | 2 | New |
| V6.5.2 | Vérifier que le client lourd gère l'indisponibilité du serveur de licences de manière sécuritaire sans exposer les fonctionnalités restreintes ni contourner les contrôles d'accès durant l'interruption. | 2 | New |

## Références

- [OWASP Transport Layer Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)
- [NIST SP 800-52 Rev. 2: Guidelines for the Selection, Configuration, and Use of TLS Implementations](https://csrc.nist.gov/publications/detail/sp/800-52/rev-2/final)
- [NIST SP 800-77 Rev. 1: Guide to IPsec VPNs](https://csrc.nist.gov/publications/detail/sp/800-77/rev-1/final)
