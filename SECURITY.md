# Security Policy

## Supported Versions

Currently supported versions with security updates:

| Version | Supported | Security Updates |
|---------|-----------|------------------|
| 2.0.0 | ✅ Yes | ✅ Yes |
| 1.1.0 | ⚠️ Maintenance only | ✅ Yes |
| < 1.1.0 | ❌ No | ❌ No |

## Reporting a Vulnerability

### How to Report

**Do NOT open a public issue for security vulnerabilities.**

Instead, please send an email to our security team at: **security@your-org.com**

### What to Include

Please include the following information in your report:

- **Description** - Clear description of the vulnerability
- **Impact** - Potential impact of the vulnerability
- **Steps to Reproduce** - Detailed steps to reproduce the issue
- **Affected Versions** - Which versions are affected
- **Proposed Fix** (optional) - If you have a suggested fix

### Response Timeline

- **Initial Response** - Within 48 hours
- **Detailed Response** - Within 7 days
- **Fix Timeline** - Depends on severity, communicated in response

### Coordination

We will coordinate with you on:
- Disclosure timeline
- Patch development
- Credit for the discovery

## Security Best Practices

### For Users

#### Installation

```bash
# Always verify the source
pip install -e .  # From official repository only

# Never install from untrusted sources
```

#### API Keys

- Store API keys in environment variables
- Never commit API keys to repositories
- Rotate keys regularly

```bash
# Set API keys securely
export TCG_ARXIV_API_KEY="your-key-here"
export TCG_S2_API_KEY="your-key-here"
```

#### Network Operations

- The crawler respects rate limits and includes user-agent identification
- All network operations have configurable timeouts
- Retry logic includes exponential backoff

### For Developers

#### Code Review

- All code changes must go through PR review
- Security-sensitive changes require additional review
- Use security-focused linting tools

#### Dependencies

```bash
# Regularly update dependencies
pip install --upgrade pip
pip list --outdated

# Check for known vulnerabilities
pip install safety
safety check
```

#### Secrets Management

- Never hardcode credentials
- Use environment variables for secrets
- Use `.env` files (properly gitignored)
- Rotate development credentials regularly

## Vulnerability Response Process

### Severity Levels

| Severity | Response Time | Example |
|----------|---------------|---------|
| Critical | 48 hours | Remote code execution |
| High | 7 days | Data exposure, authentication bypass |
| Medium | 30 days | DoS, information disclosure |
| Low | Next release | Minor issues, best practices |

### Patch Process

1. **Triaging** - Assess severity and impact
2. **Development** - Create fix in private branch
3. **Testing** - Comprehensive testing of fix
4. **Release** - Security release with vulnerability disclosure
5. **Coordination** - Credit reporter and coordinate disclosure

## Security Features

### Input Validation

- All inputs validated against JSON schemas
- Type checking on all configuration
- Sanitization of user-provided data

### Output Sanitization

- Markdown rendering prevents XSS
- JSON serialization for data transfer
- Sensitive data filtering in outputs

### Execution Safety

- Timeout protection on all operations
- Resource limits enforced
- Sandboxed tool execution
- No arbitrary code execution

### Data Privacy

- No PII collection
- No data retention beyond session
- Secure credential handling
- Audit logging for security events

## Known Security Considerations

### Network Operations

- **ArXiv API** - No authentication required, rate limited
- **Semantic Scholar API** - No API keys required for basic usage
- **RSS Feeds** - Standard HTTP requests, user-agent identified

### File System

- **Read Operations** - Limited to project directory
- **Write Operations** - Logs to designated directory, states to logs/states/
- **Execution** - Python subprocess with controlled environment

### External Data

- **Knowledge Crawl** - Data validated before storage
- **User Inputs** - Schema validated before processing
- **Downloaded Content** - Scanned and validated

## Security Audits

### Past Audits

| Date | Auditor | Scope | Results |
|------|---------|-------|---------|
| TBD | TBD | Full codebase | Pending |

### Future Audits

We plan to conduct:
- Annual security audits
- Dependency vulnerability scans
- Code security reviews

## Reaching the Security Team

### Email
**security@your-org.com**

### GPG Key
```
-----BEGIN PGP PUBLIC KEY BLOCK-----

[Public key content here]

-----END PGP PUBLIC KEY BLOCK-----
```

### Security IRC/Discord
Join #security on our Discord server for urgent security matters.

## Security Acknowledgments

We thank all researchers who have helped make tcg-ccg-deck-building-optimization more secure:

- [List of contributors will be added here]

## Policy Updates

This security policy is reviewed and updated quarterly. Last updated: 2026-07-21

For questions about this policy, please open an issue with the `security-question` label.

---

**Remember:** If you discover a security vulnerability, please report it privately to us before disclosing it publicly.
