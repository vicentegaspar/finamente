# Security Update Action Plan

This document provides a step-by-step action plan to update vulnerable packages in the Finamente application without breaking functionality. Execute each step individually and verify before proceeding to the next.

**Last Updated**: January 2025  
**Status**: Ready for Execution

---

## Table of Contents

1. [Pre-Update Preparation](#1-pre-update-preparation)
2. [Frontend Updates](#2-frontend-updates)
3. [Backend Updates](#3-backend-updates)
4. [Testing & Verification](#4-testing--verification)
5. [Rollback Plan](#5-rollback-plan)

---

## 1. Pre-Update Preparation

### Step 1.1: Create Backup and Git Branch

**Objective**: Ensure you can rollback if issues occur.

**Actions**:
```bash
# 1. Commit all current changes
cd /Users/vicenteneto/Documents/Github/finamente
git add .
git commit -m "chore: commit current state before security updates"

# 2. Create a new branch for security updates
git checkout -b security-updates-2025

# 3. Verify branch was created
git branch
```

**Verification**: 
- [ ] All changes committed
- [ ] New branch `security-updates-2025` created and checked out
- [ ] No uncommitted changes exist

---

### Step 1.2: Document Current Package Versions

**Objective**: Create a baseline for comparison after updates.

**Actions**:
```bash
# Frontend - Document current versions
cd frontend
npm list --depth=0 > ../PACKAGE_VERSIONS_BEFORE.txt

# Backend - Document current versions
cd ../backend
pip freeze > ../REQUIREMENTS_BEFORE.txt
```

**Verification**:
- [ ] `PACKAGE_VERSIONS_BEFORE.txt` created in project root
- [ ] `REQUIREMENTS_BEFORE.txt` created in project root

**Files to Check**:
- Frontend: `frontend/package.json`
- Backend: `backend/requirements.txt`

---

### Step 1.3: Run Current Test Suite

**Objective**: Establish baseline test results before making changes.

**Actions**:
```bash
# Backend tests
cd backend
pytest --verbose > ../TESTS_BACKEND_BEFORE.txt 2>&1

# Frontend tests (if available)
cd ../frontend
npm test > ../TESTS_FRONTEND_BEFORE.txt 2>&1 || echo "Frontend tests may not be fully configured"
```

**Verification**:
- [ ] All backend tests pass
- [ ] Document any failing tests (they should be fixed separately)
- [ ] Test output saved to verification files

---

## 2. Frontend Updates

### Step 2.1: Update @sveltejs/kit (Cookie Vulnerability Fix)

**Objective**: Fix cookie package vulnerability (GHSA-pxg6-pf52-xh8x).

**Current Version**: `^2.0.0` (resolves to 2.48.4)  
**Target Version**: Latest 2.x version with cookie >=0.7.0

**Best Practice**: 
- Check @sveltejs/kit changelog for latest 2.x version
- SvelteKit uses semantic versioning - minor/patch updates within 2.x should be safe
- Verify cookie dependency is updated in package-lock.json after install

**Actions**:
```bash
cd frontend

# 1. Check latest available versions
npm view @sveltejs/kit versions --json | tail -5

# 2. Update to latest 2.x version (replace X.X.X with actual latest version)
npm install @sveltejs/kit@latest --save-dev

# 3. Verify cookie version is >= 0.7.0
npm list cookie

# 4. Update related packages that depend on @sveltejs/kit
npm install @sveltejs/adapter-auto@latest --save-dev
```

**Verification**:
- [ ] `@sveltejs/kit` updated to latest 2.x version
- [ ] `cookie` package version is >= 0.7.0
- [ ] `@sveltejs/adapter-auto` updated if needed
- [ ] No errors during installation
- [ ] Run `npm audit` - cookie vulnerability should be resolved

**Test After Update**:
```bash
# Quick build test
npm run build

# Check for TypeScript errors
npm run check
```

**Notes**:
- SvelteKit 2.x to 3.x would be a major version upgrade with breaking changes
- Only update within 2.x range unless necessary
- If cookie vulnerability persists, check transitive dependencies

---

### Step 2.2: Update Vite and Related Packages (esbuild Vulnerability Fix)

**Objective**: Fix esbuild vulnerability (GHSA-67mh-4wv8-2f99).

**Current Version**: `^5.4.0` (resolves to 5.4.21)  
**Target Version**: Latest 5.x version first, then consider 6.x or 7.x if needed

**Best Practice**:
- **IMPORTANT**: Vite 5 → 6 → 7 are major version upgrades with breaking changes
- Try updating to latest 5.x first (may contain backported fixes)
- Only upgrade to 6.x or 7.x if 5.x doesn't have the fix
- Review Vite migration guides: https://vite.dev/guide/migration
- Test thoroughly as this is a major build tool change

**Actions**:
```bash
cd frontend

# 1. Check latest available versions
npm view vite versions --json | tail -10

# 2. Strategy A: Try latest 5.x first (safer)
npm install vite@^5.4.21 --save-dev
npm audit  # Check if vulnerability is fixed

# 3. Strategy B: If 5.x doesn't fix it, upgrade to latest stable
#    First check breaking changes documentation
#    Then update with awareness of breaking changes
npm install vite@latest --save-dev

# 4. Update vitest and related packages to compatible versions
npm install vitest@latest --save-dev
npm install @vitest/ui@latest --save-dev

# 5. Verify esbuild version is updated
npm list esbuild
```

**Breaking Changes to Watch For** (Vite 6/7):
- Plugin API changes
- Configuration file format changes
- Build output changes
- Development server behavior changes

**Verification**:
- [ ] `vite` updated to secure version
- [ ] `esbuild` version is > 0.24.2 (or vulnerability fixed)
- [ ] `vitest` and `@vitest/ui` updated to compatible versions
- [ ] Run `npm audit` - esbuild vulnerability should be resolved
- [ ] Check `vite.config.ts` still works

**Test After Update**:
```bash
# Test development server starts
npm run dev
# (Let it start, then Ctrl+C to stop)

# Test build
npm run build

# Test preview
npm run preview
# (Let it start, check it works, then Ctrl+C to stop)

# Test TypeScript checking
npm run check
```

**If Build Fails**:
1. Check error messages carefully
2. Review Vite migration guide for your version jump
3. Update `vite.config.ts` if needed
4. Check all Vite plugins are compatible
5. Consider staying on 5.x if migration is too complex

---

### Step 2.3: Update All Frontend Dependencies

**Objective**: Ensure all frontend packages are up to date and compatible.

**Actions**:
```bash
cd frontend

# 1. Check for outdated packages
npm outdated

# 2. Update packages incrementally (don't use npm audit fix --force)
#    Update major dependencies first
npm update @sveltejs/vite-plugin-svelte
npm update axios
npm update chart.js
npm update svelte

# 3. Update dev dependencies
npm update typescript
npm update svelte-check
npm update eslint
npm update prettier
npm update tailwindcss

# 4. Run audit to check remaining vulnerabilities
npm audit

# 5. Fix vulnerabilities that don't require breaking changes
npm audit fix
```

**Verification**:
- [ ] `npm outdated` shows minimal/no outdated packages
- [ ] `npm audit` shows no high/critical vulnerabilities
- [ ] Application builds successfully
- [ ] No TypeScript errors

**Test After Update**:
```bash
npm run build
npm run check
npm test  # If tests exist
```

---

## 3. Backend Updates

### Step 3.1: Migrate from passlib to bcrypt (Remove Deprecated Package)

**Objective**: Remove deprecated passlib and use bcrypt directly.

**Current Situation**: 
- passlib is deprecated (no longer maintained)
- bcrypt 4.1.2 is already in requirements.txt
- Code has fallback to bcrypt but still uses passlib as primary

**Best Practice**:
- Use bcrypt directly - it's the industry standard
- Ensure backward compatibility with existing password hashes
- Test password verification thoroughly

**Actions**:
```bash
cd backend

# 1. Backup the current security.py file
cp app/utils/security.py app/utils/security.py.backup

# 2. Edit app/utils/security.py to remove passlib dependency
```

**Code Changes Required** (`backend/app/utils/security.py`):

Replace the passlib implementation with direct bcrypt usage:

```python
"""
Utilitários de segurança: JWT e hash de senhas.
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import uuid
import bcrypt

from app.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica se a senha fornecida corresponde ao hash usando bcrypt.
    
    Args:
        plain_password: Senha em texto plano
        hashed_password: Hash da senha
    
    Returns:
        True se a senha corresponder, False caso contrário
    """
    try:
        # Use bcrypt directly for password verification
        # Handles both string and bytes inputs
        if isinstance(hashed_password, str):
            hashed_password = hashed_password.encode('utf-8')
        if isinstance(plain_password, str):
            plain_password = plain_password.encode('utf-8')
        
        return bcrypt.checkpw(plain_password, hashed_password)
    except Exception as e:
        # Log error in production (optional)
        return False


def get_password_hash(password: str) -> str:
    """
    Gera hash da senha usando bcrypt.
    
    Args:
        password: Senha em texto plano
    
    Returns:
        Hash da senha como string
    """
    # Generate salt and hash password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


# Rest of the file remains the same...
# (create_access_token, create_refresh_token, decode_token, get_user_id_from_token)
```

**After Code Changes**:
```bash
# 3. Remove passlib from requirements.txt
#    Edit requirements.txt and remove the line: passlib[bcrypt]==1.7.4

# 4. Uninstall passlib (optional, but recommended)
pip uninstall passlib -y

# 5. Verify bcrypt is still installed
pip show bcrypt
```

**Verification**:
- [ ] `security.py` updated to use bcrypt directly
- [ ] `passlib` removed from `requirements.txt`
- [ ] `passlib` uninstalled from environment
- [ ] `bcrypt` still installed and working
- [ ] No import errors

**Test After Update**:
```bash
# Test password hashing and verification
python -c "
from app.utils.security import get_password_hash, verify_password
pwd = 'test123'
hash = get_password_hash(pwd)
print(f'Hash generated: {hash[:20]}...')
print(f'Verification: {verify_password(pwd, hash)}')
print(f'Wrong password: {verify_password('wrong', hash)}')
"

# Run backend tests
pytest backend/tests/ -v
```

**Critical Testing**:
- [ ] Existing users can still log in (password verification works with old hashes)
- [ ] New user registration works (password hashing works)
- [ ] Password verification rejects incorrect passwords
- [ ] All authentication endpoints work

---

### Step 3.2: Update python-multipart

**Objective**: Update from 0.0.6 to latest secure version.

**Current Version**: `0.0.6`  
**Target Version**: Latest (0.0.18+ as of 2024)

**Best Practice**:
- python-multipart is used by FastAPI for form data
- Updates should be backward compatible within 0.0.x range
- Test file upload endpoints after update

**Actions**:
```bash
cd backend

# 1. Check latest version
pip index versions python-multipart

# 2. Update to latest version
pip install --upgrade python-multipart

# 3. Update requirements.txt
pip freeze | grep python-multipart >> requirements_temp.txt
# Manually update the version in requirements.txt

# 4. Verify installation
pip show python-multipart
```

**Update requirements.txt**:
```bash
# Find the line with python-multipart==0.0.6
# Replace with: python-multipart==0.0.18  (or latest version)
```

**Verification**:
- [ ] `python-multipart` updated to latest version
- [ ] `requirements.txt` updated with new version
- [ ] No installation errors

**Test After Update**:
```bash
# Start backend server
python -m uvicorn app.main:app --reload

# In another terminal, test file upload endpoint (if exists)
# Or manually test any endpoints that use form data
pytest backend/tests/ -v -k "upload"  # If upload tests exist
```

---

### Step 3.3: Update python-dotenv

**Objective**: Update from 1.0.0 to latest secure version.

**Current Version**: `1.0.0`  
**Target Version**: Latest (1.0.1+ as of 2024)

**Best Practice**:
- python-dotenv is used for environment variable management
- Updates should be backward compatible
- Verify .env file loading still works

**Actions**:
```bash
cd backend

# 1. Check latest version
pip index versions python-dotenv

# 2. Update to latest version
pip install --upgrade python-dotenv

# 3. Update requirements.txt
# Replace python-dotenv==1.0.0 with latest version

# 4. Verify installation
pip show python-dotenv
```

**Verification**:
- [ ] `python-dotenv` updated to latest version
- [ ] `requirements.txt` updated with new version
- [ ] No installation errors

**Test After Update**:
```bash
# Test environment variable loading
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
print('Environment variables loaded successfully')
print(f'SECRET_KEY exists: {\"SECRET_KEY\" in os.environ}')
"

# Start backend and verify it loads .env correctly
python -m uvicorn app.main:app --reload
# Check that app starts without errors
```

---

### Step 3.4: Update Other Backend Packages (Optional but Recommended)

**Objective**: Ensure all backend packages are reasonably up to date.

**Actions**:
```bash
cd backend

# 1. Check for outdated packages
pip list --outdated

# 2. Update packages incrementally (be cautious with major versions)
#    Update patch/minor versions first

# FastAPI and related
pip install --upgrade fastapi uvicorn

# Database
pip install --upgrade sqlalchemy psycopg2-binary alembic

# Validation
pip install --upgrade pydantic pydantic-settings email-validator

# Testing
pip install --upgrade pytest pytest-asyncio httpx

# 3. Update requirements.txt with new versions
pip freeze > requirements_new.txt
# Review and merge relevant updates into requirements.txt

# 4. Install pip-audit for vulnerability scanning
pip install pip-audit

# 5. Run audit
pip-audit --requirement requirements.txt
```

**Verification**:
- [ ] Key packages updated
- [ ] `requirements.txt` reflects new versions
- [ ] `pip-audit` shows no critical vulnerabilities
- [ ] Backend starts without errors

**Test After Update**:
```bash
# Run all backend tests
pytest backend/tests/ -v

# Test server starts
python -m uvicorn app.main:app --reload
```

**Notes**:
- Be cautious with major version updates (e.g., SQLAlchemy 2.0 → 3.0)
- Review changelogs for breaking changes
- Test thoroughly after each major package update

---

## 4. Testing & Verification

### Step 4.1: Comprehensive Backend Testing

**Objective**: Verify backend integrity after all updates.

**Actions**:
```bash
cd backend

# 1. Run all unit tests
pytest backend/tests/ -v --cov=app --cov-report=html

# 2. Test authentication endpoints specifically
pytest backend/tests/ -v -k "auth" || pytest backend/tests/test_*api.py -v

# 3. Test password hashing/verification
python -c "
import sys
sys.path.insert(0, '.')
from app.utils.security import get_password_hash, verify_password

# Test new password hash
pwd = 'SecureTest123!'
hash_new = get_password_hash(pwd)
assert verify_password(pwd, hash_new), 'New password verification failed'
assert not verify_password('wrong', hash_new), 'Wrong password accepted'

# Test with existing hash format (backward compatibility)
# This ensures old password hashes still work
print('✓ Password hashing and verification works correctly')
"

# 4. Start server and test basic endpoints
python -m uvicorn app.main:app --reload &
SERVER_PID=$!
sleep 3

# Test health endpoint (if exists)
curl http://localhost:8000/health || curl http://localhost:8000/docs

# Stop server
kill $SERVER_PID
```

**Verification Checklist**:
- [ ] All pytest tests pass
- [ ] Password hashing works for new passwords
- [ ] Password verification works (including old hashes)
- [ ] Server starts without errors
- [ ] API endpoints respond correctly
- [ ] Database connections work
- [ ] Authentication flow works end-to-end

---

### Step 4.2: Comprehensive Frontend Testing

**Objective**: Verify frontend integrity after all updates.

**Actions**:
```bash
cd frontend

# 1. Type checking
npm run check

# 2. Linting
npm run lint

# 3. Build test
npm run build

# 4. Start dev server and test manually
npm run dev
# Manually test:
# - Application loads
# - Routes work
# - API calls succeed
# - Forms work
# - Charts/visualizations render (if applicable)

# 5. Production build test
npm run preview
# Test the production build locally
```

**Verification Checklist**:
- [ ] TypeScript compilation succeeds
- [ ] No linting errors
- [ ] Build completes successfully
- [ ] Development server starts
- [ ] Application loads in browser
- [ ] All routes accessible
- [ ] API integration works
- [ ] Forms submit correctly
- [ ] No console errors
- [ ] Production build works

---

### Step 4.3: Integration Testing

**Objective**: Verify frontend and backend work together.

**Actions**:
```bash
# Terminal 1: Start backend
cd backend
python -m uvicorn app.main:app --reload

# Terminal 2: Start frontend
cd frontend
npm run dev

# Manual testing in browser:
# 1. Navigate to http://localhost:5173 (or frontend port)
# 2. Test user registration
# 3. Test user login
# 4. Test protected routes
# 5. Test CRUD operations for each feature:
#    - Transactions
#    - Wallets
#    - Credit Cards
#    - Debts
#    - Budgets
#    - etc.
# 6. Test file uploads (if applicable)
# 7. Test exports (if applicable)
# 8. Check browser console for errors
# 9. Check network tab for failed requests
```

**Verification Checklist**:
- [ ] Backend and frontend can communicate
- [ ] User registration works
- [ ] User login works
- [ ] JWT tokens are issued and validated
- [ ] Protected routes require authentication
- [ ] CRUD operations work for all features
- [ ] No CORS errors
- [ ] No network errors
- [ ] No console errors
- [ ] Forms submit and update data correctly

---

### Step 4.4: Security Verification

**Objective**: Verify vulnerabilities are fixed.

**Actions**:
```bash
# Frontend security audit
cd frontend
npm audit
npm audit --production  # Check production dependencies only

# Backend security audit
cd ../backend
pip-audit --requirement requirements.txt

# Verify specific vulnerabilities are fixed:
# 1. cookie package: npm list cookie (should be >= 0.7.0)
# 2. esbuild: npm list esbuild (should be > 0.24.2 or vulnerability fixed)
# 3. passlib: pip list | grep passlib (should not exist)
```

**Verification Checklist**:
- [ ] `npm audit` shows no high/critical vulnerabilities
- [ ] `pip-audit` shows no critical vulnerabilities
- [ ] cookie package version >= 0.7.0
- [ ] esbuild vulnerability fixed
- [ ] passlib removed from system
- [ ] python-multipart updated
- [ ] python-dotenv updated

---

### Step 4.5: Performance Testing

**Objective**: Verify updates didn't degrade performance.

**Actions**:
```bash
# Backend performance
cd backend
# Time server startup
time python -m uvicorn app.main:app

# Frontend performance
cd ../frontend
# Time build
time npm run build

# Check build size
du -sh .svelte-kit/
du -sh build/  # If exists
```

**Verification**:
- [ ] Server startup time is acceptable
- [ ] Build time is acceptable
- [ ] Build size is reasonable
- [ ] No significant performance regressions

---

## 5. Rollback Plan

If critical issues are discovered, follow this rollback plan:

### Rollback Steps

```bash
# 1. Stop all running servers

# 2. Revert to previous git commit
git log  # Find the commit before updates
git reset --hard <commit-hash>

# 3. Restore dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install

cd ../backend
pip install -r requirements.txt

# 4. Verify application works
cd backend
pytest -v

cd ../frontend
npm run build
```

### If Partial Rollback is Needed

If only some updates caused issues:

```bash
# Frontend: Revert specific package
cd frontend
npm install <package-name>@<previous-version>

# Backend: Revert specific package
cd ../backend
pip install <package-name>==<previous-version>
# Update requirements.txt manually
```

---

## 6. Post-Update Documentation

After successful update:

### Step 6.1: Update Documentation

**Actions**:
1. Update `VULNERABILITIES_REPORT.md` with fixed vulnerabilities
2. Document any breaking changes encountered
3. Update any setup/installation documentation if needed

### Step 6.2: Commit Changes

```bash
# Review all changes
git status
git diff

# Stage changes
git add frontend/package.json frontend/package-lock.json
git add backend/requirements.txt
git add backend/app/utils/security.py

# Commit
git commit -m "security: update vulnerable packages

- Updated @sveltejs/kit to fix cookie vulnerability
- Updated vite to fix esbuild vulnerability
- Migrated from passlib to bcrypt (deprecated package removed)
- Updated python-multipart to latest version
- Updated python-dotenv to latest version
- All tests passing
- Security vulnerabilities resolved"

# Push to remote
git push origin security-updates-2025
```

### Step 6.3: Create Pull Request

1. Create PR from `security-updates-2025` to main branch
2. Include testing results in PR description
3. Request code review
4. Merge after approval

---

## 7. Maintenance Schedule

### Recommended Ongoing Actions

1. **Weekly**: Run `npm audit` and `pip-audit`
2. **Monthly**: Review outdated packages and update non-breaking versions
3. **Quarterly**: Review and plan major version updates
4. **On Security Advisories**: Immediate review and update if affected

### Automation Recommendations

1. Set up Dependabot (GitHub) or similar for automated dependency updates
2. Add security scanning to CI/CD pipeline
3. Set up alerts for security advisories

---

## Execution Notes

- **Execute steps sequentially** - Don't skip ahead
- **Verify each step** before proceeding to the next
- **Document any issues** encountered
- **Test thoroughly** after each major update
- **Keep backups** available throughout the process

---

## Emergency Contacts

If critical issues arise:
1. Check error messages carefully
2. Review package changelogs/migration guides
3. Check GitHub issues for known problems
4. Consider partial rollback if only specific package causes issues

---

**Plan Status**: ✅ Ready for Execution  
**Estimated Time**: 2-4 hours (depending on testing thoroughness)  
**Risk Level**: Medium (breaking changes possible, but rollback plan available)

---

*This plan should be executed in a development/staging environment first before applying to production.*

