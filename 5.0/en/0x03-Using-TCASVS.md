# Using the TCASVS

## Thick Client Application Security Verification Levels

The TCASVS defines three priority-based security verification levels, with each level increasing in depth and rigour. Following the OWASP ASVS 5.0 philosophy, levels are allocated primarily by balancing **risk reduction against implementation effort**, rather than by dictating which assessment technique must be used or prescribing rigid rules tied solely to data categories. Organizations should start at Level 1 to establish a critical first-layer baseline and progress toward higher levels according to their application's threat exposure, maturity, and user expectations.

### Verification Methodology and the Fallacy of Testability

Earlier verification standards often equated Level 1 with "black-box" external or binary-only testing and reserved source-code and architecture review for Level 2 and above. In practice, ease of black-box testing is a poor proxy for security impact: some of the highest-impact controls (such as threat modeling, build integrity, or safe library loading) cannot be reliably verified through black-box binary inspection alone, while pure black-box testing without documentation or source access is slower and misses systemic weaknesses.

TCASVS levels therefore define **which security controls are prioritized**, not how limited the assessor's visibility should be. Across all three levels, organizations and verifiers are strongly encouraged to use **hybrid verification**—combining architecture and documentation review, source-code and build-configuration inspection, automated tooling, and dynamic/binary testing—to achieve accurate, repeatable assurance.

### TCASVS Level 1 — First-Layer Baseline

Level 1 represents the critical starting point and minimum first-layer defense that all thick client applications should achieve, keeping the barrier to entry practical while addressing high-likelihood endpoint risks that require few preconditions to exploit: hardcoded credentials, missing TLS or certificate validation, disabled binary exploit mitigations (ASLR, DEP), unsafe DLL/library loading, unsigned auto-updates, and injection or unsafe file/IPC input handling.

Level 1 is not restricted to controls verifiable via black-box binary testing; verifying Level 1 effectively may draw on architecture documentation, build configurations, source code, and runtime testing.

### TCASVS Level 2 — Standard

Level 2 is the target that most thick client applications should strive to achieve. It builds on Level 1 to address broader, more complex, or multi-step thick-client attack scenarios, including structured threat modeling with data flow diagrams, source and build-pipeline secret hygiene, privilege separation and sandboxing, certificate pinning, authenticated IPC, non-pageable memory protection, SAST and fuzzing in the development lifecycle, and secure key derivation and nonce management.

### TCASVS Level 3 — Advanced

Level 3 is intended for applications requiring the highest level of security assurance—particularly those operating in hostile local environments where the endpoint OS, co-resident processes, or local user cannot be trusted, or where targeted attacks by skilled adversaries carry severe impact (such as critical infrastructure control, high-value financial trading, regulated high-assurance workloads, anti-cheat, or DRM).

Level 3 adds defense-in-depth and high-effort controls including hardware-backed key isolation (TPM, Secure Enclave, HSM), hardware-assisted exploit mitigations (CET, PAC/BTI), runtime integrity self-checks and anti-debugging, coverage-guided fuzzing, and cryptographic inventory management.

### Selecting a Target Level

Rather than applying a rigid formula, organizations should evaluate their threat model, adversary capabilities, operational environment, and engineering maturity to choose the target level appropriate for their product—and may selectively pull individual higher-level controls (for example, hardware-backed key storage or IPC integrity) into an L1 or L2 roadmap wherever specific product risks warrant them.

## Applying the Standard

### For Developers

Use TCASVS requirements as security acceptance criteria during development:

1. Identify your target level based on the application's risk profile.
2. Review relevant chapter requirements during design and implementation.
3. Implement requirements as verifiable security controls.
4. Write test cases that validate each requirement is met.

### For Security Testers

Use TCASVS as a testing framework:

1. Scope the assessment to the appropriate level.
2. Use chapter requirements as test cases.
3. Document findings against specific requirement IDs.
4. Report gaps as deviations from the target level.

### For Organizations

Use TCASVS as a governance tool:

1. Define the target level in security policies.
2. Include TCASVS compliance in vendor assessments and procurement.
3. Track compliance over time as a maturity metric.
4. Use gaps between current state and target level to prioritize security investment.

## Scope

The TCASVS covers security requirements specific to thick client applications — software that executes locally on user-controlled endpoints. This includes:

- Desktop applications (Windows, macOS, Linux)
- Native applications with local installation
- Client-server applications where the client runs outside a browser
- Electron, Qt, WPF, WinForms, Swing, and similar framework applications
- Games and multimedia applications
- Enterprise tools and productivity software

The TCASVS does **not** cover:

- Server-side API security (use [OWASP ASVS](https://github.com/OWASP/ASVS))
- Mobile applications (use [OWASP MASVS](https://github.com/OWASP/owasp-masvs))
- Web applications running in a browser (use OWASP ASVS)
- IoT firmware (specialized standards apply)

Where thick clients communicate with backend services, the TCASVS covers the client-side implementation of that communication. Server-side security should be verified independently using the ASVS.
