# Security Policy

## Supported versions

ECX ships from the `main` branch. Security fixes land on `main` only, so please run the latest version before reporting.

## Reporting a vulnerability

Please don't open a public issue for a security problem.

Send a direct message to [@nerfsaksham on X](https://x.com/nerfsaksham) with:

- what you found and where (file, skill, hook or script)
- steps to reproduce it
- what an attacker could do with it

## Scope

ECX runs hooks, scripts and skills on your own machine with your own permissions. Reports that matter most:

- a hook, script or skill that runs commands or writes files you didn't ask for
- anything that leaks secrets, API keys or vault contents
- the installer changing files outside what it documents
