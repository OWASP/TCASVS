# Annexe B : Références

## Projets OWASP

1. OWASP Application Security Verification Standard (ASVS) : <https://owasp.org/www-project-application-security-verification-standard/>
2. OWASP Mobile Application Security Verification Standard (MASVS) : <https://owasp.org/www-project-mobile-security/>
3. OWASP Software Assurance Maturity Model (SAMM) : <https://owasp.org/www-project-samm/>
4. Modélisation des menaces OWASP (Threat Modeling) : <https://owasp.org/www-community/Threat_Modeling>
5. Série d'aide-mémoire OWASP (Cheat Sheet Series) : <https://cheatsheetseries.owasp.org/>

## Normes et cadres de référence

1. NIST SP 800-57 — Gestion des clés cryptographiques (Key Management) : <https://csrc.nist.gov/publications/detail/sp/800-57-part-1/rev-5/final>
2. NIST SP 800-131A — Transition des algorithmes cryptographiques : <https://csrc.nist.gov/publications/detail/sp/800-131a/rev-2/final>
3. NIST SP 800-218 — Cadre de développement logiciel sécuritaire (SSDF) : <https://csrc.nist.gov/publications/detail/sp/800-218/final>
4. NIST SP 800-52 — Lignes directrices relatives à TLS : <https://csrc.nist.gov/publications/detail/sp/800-52/rev-2/final>
5. SLSA — Supply Chain Levels for Software Artifacts : <https://slsa.dev/>
6. CWE/SANS Top 25 : <https://cwe.mitre.org/top25/>

## Références de sécurité des plateformes

1. Microsoft Security Development Lifecycle (SDL) : <https://www.microsoft.com/en-us/securityengineering/sdl>
2. Documentation Microsoft DPAPI : <https://learn.microsoft.com/en-us/windows/win32/seccng/cng-dpapi>
3. Apple Keychain Services : <https://developer.apple.com/documentation/security/keychain_services>
4. Trousseau du noyau Linux (Linux Kernel Keyring) : <https://man7.org/linux/man-pages/man7/keyrings.7.html>

## Catégories CWE pertinentes

| Identifiant CWE | Intitulé |
|-----------------|----------|
| CWE-20 | Validation inadéquate des entrées (Improper Input Validation) |
| CWE-78 | Injection de commandes du système d'exploitation (OS Command Injection) |
| CWE-94 | Injection de code (Code Injection) |
| CWE-120 | Copie de tampon sans vérification de la taille de l'entrée (Buffer Copy without Checking Size of Input) |
| CWE-190 | Dépassement ou bouclage d'entier (Integer Overflow or Wraparound) |
| CWE-250 | Exécution avec des privilèges superflus (Execution with Unnecessary Privileges) |
| CWE-311 | Absence de chiffrement des données sensibles (Missing Encryption of Sensitive Data) |
| CWE-316 | Stockage en clair d'informations sensibles en mémoire (Cleartext Storage of Sensitive Information in Memory) |
| CWE-319 | Transmission en clair d'informations sensibles (Cleartext Transmission of Sensitive Information) |
| CWE-321 | Utilisation d'une clé cryptographique codée en dur (Use of Hard-coded Cryptographic Key) |
| CWE-327 | Utilisation d'un algorithme cryptographique obsolète ou risqué (Use of a Broken or Risky Cryptographic Algorithm) |
| CWE-416 | Utilisation de mémoire après libération (Use After Free) |
| CWE-434 | Téléversement sans restriction d'un fichier de type dangereux (Unrestricted Upload of File with Dangerous Type) |
| CWE-494 | Téléchargement de code sans vérification d'intégrité (Download of Code Without Integrity Check) |
| CWE-502 | Désérialisation de données non fiables (Deserialization of Untrusted Data) |
| CWE-522 | Identifiants insuffisamment protégés (Insufficiently Protected Credentials) |
| CWE-611 | Restriction inadéquate des références d'entités externes XML (XXE) |
| CWE-693 | Défaillance d'un mécanisme de protection (Protection Mechanism Failure) |
| CWE-798 | Utilisation d'identifiants codés en dur (Use of Hard-coded Credentials) |
| CWE-922 | Stockage non sécuritaire d'informations sensibles (Insecure Storage of Sensitive Information) |
| CWE-1053 | Documentation de conception manquante (Missing Documentation for Design) |
