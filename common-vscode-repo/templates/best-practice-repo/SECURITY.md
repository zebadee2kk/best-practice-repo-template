# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in this project, please email security@example.com instead of using the issue tracker. Please include the following information in your email:

- Description of the vulnerability
- Potential impact
- Steps to reproduce or proof-of-concept
- Any known workarounds

We will acknowledge your email within 48 hours and will send a more detailed response within 72 hours indicating the next steps in handling your report.

## Responsible Disclosure

We ask that you:

1. Give us a reasonable time to fix the vulnerability before public disclosure
2. Avoid public discussion of the vulnerability until it's been fixed and disclosed
3. Don't access, modify, or delete data beyond what's necessary to demonstrate the vulnerability
4. Don't degrade the performance of or interrupt the use of the service

## Security Updates

Security patches will be released as soon as possible after verification and fix has been prepared.

## Supported Versions

| Version | Supported | Security Updates Until |
|---------|-----------|------------------------|
| 2.x     | ✅        | Current Release        |
| 1.x     | ⚠️        | 2025-12-31            |
| 0.x     | ❌        | Not Supported         |

## Best Practices for Users

When using this project, please follow these security best practices:

1. Keep your dependencies up to date
2. Read the release notes before upgrading
3. Review the changelog for security-related updates
4. Report any vulnerabilities you find responsibly

## Bug Bounty

Currently, we do not have a formal bug bounty program. However, we greatly appreciate security researchers who responsibly disclose vulnerabilities.

## Security Considerations

### When Using This Project

- Store any sensitive credentials in environment variables, not in code
- Never commit `.env` files or configuration files with secrets
- Use authentication and authorization where applicable
- Keep your dependencies updated
- Review code before using it in production

## Acknowledgments

We appreciate the dedication of security researchers to improving this project's security. When we fix a vulnerability, we will publicly acknowledge your contribution (if you wish) in the release notes.
