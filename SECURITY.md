# Security Policy

## Scope

This project handles software and may eventually interface with biosignal hardware and external devices. Security reports are welcome for vulnerabilities in the repository's code, dependencies, data handling or command interfaces.

## Reporting a vulnerability

Please do not publish exploitable vulnerabilities, private EEG recordings, personal data or credentials in a public issue. Use GitHub's **Report a vulnerability** feature (Security tab) if enabled. If it is unavailable, contact the repository owner privately through GitHub.

Include the affected version/commit, impact, reproduction steps and a suggested mitigation when safe to do so.

## Safety boundaries

- Never test against a person's body or live device without appropriate authorization and safeguards.
- Do not bypass device interlocks or emergency stops.
- Treat EEG recordings as sensitive personal data.
- Do not commit API keys, passwords, tokens or private datasets.

We will acknowledge reports and coordinate remediation in good faith. No fixed response-time guarantee is made while the project is volunteer-maintained.
