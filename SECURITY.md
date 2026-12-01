# Security Policy

## Supported versions

Security fixes are applied to the latest release line (`26.3.x`/`26.3-SNAPSHOT` while it is in development). Older releases may not receive fixes.

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Use GitHub's private vulnerability reporting:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability**.
3. Include the plugin version, server/API version, reproduction steps and any relevant logs (remove database passwords and webhook URLs).

You will receive a response as soon as possible. Please allow time for a fix before disclosing the issue publicly.

## Scope

In scope: remote code execution, permission bypasses, SQL injection, path traversal, secret leakage, and denial-of-service issues caused by the plugin.

Out of scope: issues that require server-operator access, intentionally configurable behavior, and problems in third-party plugins or server software.
