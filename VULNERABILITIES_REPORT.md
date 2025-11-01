# Security Vulnerabilities Report

This document lists all packages with known vulnerabilities found in the frontend and backend dependencies.

## Frontend Vulnerabilities (npm packages)

### 1. cookie package
- **Currently Installed**: @sveltejs/kit@2.48.4 (contains vulnerable cookie dependency)
- **Vulnerable Dependency**: cookie <0.7.0
- **Severity**: Low
- **Vulnerability**: GHSA-pxg6-pf52-xh8x
- **CWE**: CWE-74 (Injection)
- **Description**: cookie accepts cookie name, path, and domain with out of bounds characters
- **Affected Packages**:
  - @sveltejs/kit@2.48.4 (currently installed, but contains vulnerable cookie dependency)
  - @sveltejs/adapter-auto@3.3.1 (depends on @sveltejs/kit)
- **Fix Available**: Update @sveltejs/kit to a version that includes cookie >=0.7.0
  - Note: npm audit suggests updating to @sveltejs/kit@0.0.30 (which seems incorrect)
  - Check @sveltejs/kit changelog for latest version with cookie fix
- **URL**: https://github.com/advisories/GHSA-pxg6-pf52-xh8x

### 2. esbuild package
- **Currently Installed**: vite@5.4.21 (contains vulnerable esbuild dependency)
- **Vulnerable Dependency**: esbuild <=0.24.2
- **Severity**: Moderate
- **Vulnerability**: GHSA-67mh-4wv8-2f99
- **CWE**: CWE-346 (Origin Validation Error)
- **CVSS Score**: 5.3 (CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:H/I:N/A:N)
- **Description**: esbuild enables any website to send any requests to the development server and read the response
- **Affected Packages**:
  - vite@5.4.21 (currently installed, needs upgrade)
  - vitest@2.1.9 (depends on vite)
  - @vitest/ui@2.1.9 (depends on vitest)
  - @vitest/mocker (depends on vite)
  - vite-node (depends on vite)
- **Fix Available**: Update vite to version 7.1.12 or later (breaking change)
- **URL**: https://github.com/advisories/GHSA-67mh-4wv8-2f99

### Summary of Frontend Vulnerabilities
- **Total**: 9 vulnerabilities (3 low, 6 moderate)
- **Breaking Changes Required**: Yes (both vulnerabilities require major version updates)
- **Recommendation**: Test thoroughly before upgrading as breaking changes are involved

---

## Backend Vulnerabilities (Python packages)

### 1. passlib (Deprecated Package)
- **Current Version**: 1.7.4
- **Status**: ⚠️ **DEPRECATED**
- **Issue**: Passlib is no longer maintained and has been deprecated
- **Risk**: Deprecated packages do not receive security updates
- **Recommendation**: Migrate to using `bcrypt` directly (already in dependencies)
- **Note**: You're already using `bcrypt==4.1.2` in requirements.txt, so you can remove passlib

### 2. python-multipart
- **Current Version**: 0.0.6
- **Status**: ⚠️ **Very old version**
- **Issue**: Version 0.0.6 is extremely outdated (latest is 0.0.18+ as of 2024)
- **Risk**: Older versions may contain unpatched security vulnerabilities
- **Recommendation**: Update to latest stable version (0.0.18 or later)
- **Action**: Run `pip install --upgrade python-multipart`

### 3. python-dotenv
- **Current Version**: 1.0.0
- **Status**: ⚠️ **Outdated**
- **Issue**: Version 1.0.0 is very old (latest is 1.0.1+ as of 2024)
- **Risk**: May contain unpatched vulnerabilities
- **Recommendation**: Update to latest stable version (1.0.1 or later)
- **Action**: Run `pip install --upgrade python-dotenv`

---

## Packages Requiring Manual Review

The following packages should be checked for known vulnerabilities using tools like `pip-audit` or `safety`:

### Authentication & Security
- `python-jose[cryptography]==3.3.0`
- `bcrypt==4.1.2`
- `python-dotenv==1.0.0`

### Web Framework
- `fastapi==0.109.0`
- `uvicorn[standard]==0.27.0`

### Database
- `sqlalchemy==2.0.25`
- `psycopg2-binary==2.9.9`
- `alembic==1.13.1`

### Data Processing
- `pandas==2.1.4`
- `matplotlib==3.8.2`
- `openpyxl==3.1.2`
- `xlsxwriter==3.1.9`
- `reportlab==4.0.7`

### Testing
- `pytest==7.4.4`
- `pytest-asyncio==0.21.1`
- `httpx==0.25.2`

### Validation
- `pydantic==2.5.3`
- `pydantic-settings==2.1.0`
- `email-validator==2.1.0`

### Utilities
- `python-dateutil==2.8.2`

---

## Recommended Actions

### Frontend (High Priority)
1. **Update @sveltejs/kit** (currently 2.48.4) to latest version that fixes cookie vulnerability
   - Check if a patch version is available, or update to latest 2.x version
   - Verify that the cookie dependency is updated to >=0.7.0
2. **Update vite** (currently 5.4.21) to version 7.1.12 or later to fix esbuild vulnerability
   - ⚠️ **Breaking change** (major version upgrade) - Test thoroughly after upgrade
3. Update related packages: `vitest@2.1.9`, `@vitest/ui@2.1.9` to versions compatible with vite 7.x

### Backend (High Priority)
1. **Remove passlib** dependency and use `bcrypt` directly
   - Passlib is deprecated and should not be used
2. **Update python-multipart** to latest version (currently 0.0.6 → latest)
3. **Update python-dotenv** to latest version (currently 1.0.0 → latest)

### Backend (Medium Priority)
1. Install `pip-audit` or `safety` to automatically check Python packages:
   ```bash
   pip install pip-audit
   pip-audit --requirement requirements.txt
   ```
2. Review and update all outdated packages listed above

---

## Testing Checklist After Updates

- [ ] Frontend builds successfully
- [ ] Frontend tests pass
- [ ] Backend starts without errors
- [ ] Backend tests pass
- [ ] Authentication flow works correctly
- [ ] API endpoints respond correctly
- [ ] Database migrations work correctly
- [ ] File upload functionality works (python-multipart related)

---

## Notes

- **npm audit** has been run and identified vulnerabilities in frontend packages
- **pip-audit** is recommended for backend packages but requires installation
- Some packages may need major version updates that require code changes
- Always test in a development environment before deploying to production
- Consider setting up automated dependency scanning in CI/CD pipeline

---

---

## Installation Instructions for Python Vulnerability Scanning

To get comprehensive vulnerability information for Python packages, install and run pip-audit:

```bash
# Install pip-audit
pip install pip-audit

# Run audit on requirements.txt
cd backend
pip-audit --requirement requirements.txt

# For JSON output (programmatic processing)
pip-audit --requirement requirements.txt --format=json
```

Alternatively, use safety:

```bash
# Install safety
pip install safety

# Run safety check
safety check --file requirements.txt
```

---

*Report generated on: January 2025*
*Frontend packages audited via: npm audit*
*Backend packages: Manual review (recommend using pip-audit for comprehensive check)*
*Note: This report is based on automated npm audit and manual review. For comprehensive Python package vulnerability scanning, install and run pip-audit.*

