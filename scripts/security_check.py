#!/usr/bin/env python3
"""
Security Checklist Script

Automated security checks for AgentForge before deployment.
Run before every production deployment to catch security issues.

Usage:
    python scripts/security_check.py
    python scripts/security_check.py --fix  # Auto-fix some issues
"""

import os
import re
import sys
import json
import subprocess
from pathlib import Path
from typing import List, Dict, Tuple
from dataclasses import dataclass

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

try:
    from app.core.config import settings
    BACKEND_AVAILABLE = True
except ImportError:
    BACKEND_AVAILABLE = False
    print("⚠️  Backend not importable, skipping backend-specific checks")


@dataclass
class CheckResult:
    """Result of a security check"""
    name: str
    passed: bool
    message: str
    severity: str = "medium"  # low, medium, high, critical
    fixable: bool = False


class SecurityChecker:
    """Automated security checker"""
    
    def __init__(self, auto_fix: bool = False):
        self.auto_fix = auto_fix
        self.results: List[CheckResult] = []
        self.root_dir = Path(__file__).parent.parent
    
    def run_all_checks(self) -> bool:
        """Run all security checks. Returns True if all passed."""
        print("🔒 AgentForge Security Checklist\n")
        print("=" * 60)
        
        # Environment checks
        print("\n📋 Environment Variables")
        self.check_env_vars_set()
        self.check_no_secrets_in_code()
        self.check_env_files_gitignored()
        
        # Configuration checks
        if BACKEND_AVAILABLE:
            print("\n⚙️  Configuration")
            self.check_cors_configured()
            self.check_https_enforced()
            self.check_debug_disabled()
            self.check_secret_key_strong()
        
        # Code security
        print("\n🔍 Code Security")
        self.check_no_hardcoded_secrets()
        self.check_sql_injection_safety()
        self.check_xss_protection()
        
        # Dependencies
        print("\n📦 Dependencies")
        self.check_vulnerable_dependencies()
        
        # Infrastructure
        if BACKEND_AVAILABLE:
            print("\n🏗️  Infrastructure")
            self.check_rate_limiting()
            self.check_encryption_configured()
        
        # Print summary
        self._print_summary()
        
        # Return True if all checks passed
        return all(r.passed for r in self.results)
    
    # ==========================================
    # Environment Variable Checks
    # ==========================================
    
    def check_env_vars_set(self):
        """Check that all required environment variables are set"""
        required_vars = [
            ("DATABASE_URL", "critical"),
            ("SECRET_KEY", "critical"),
            ("CLERK_SECRET_KEY", "critical"),
            ("AWS_ACCESS_KEY_ID", "high"),
            ("AWS_SECRET_ACCESS_KEY", "high"),
            ("ENCRYPTION_KEY", "critical"),
            ("QDRANT_URL", "high"),
        ]
        
        missing_vars = []
        
        for var_name, severity in required_vars:
            if not os.getenv(var_name):
                missing_vars.append(var_name)
                self.results.append(CheckResult(
                    name=f"Environment variable: {var_name}",
                    passed=False,
                    message=f"❌ {var_name} is not set",
                    severity=severity
                ))
            else:
                self.results.append(CheckResult(
                    name=f"Environment variable: {var_name}",
                    passed=True,
                    message=f"✅ {var_name} is set"
                ))
        
        if missing_vars:
            print(f"  ❌ Missing environment variables: {', '.join(missing_vars)}")
        else:
            print("  ✅ All required environment variables are set")
    
    def check_no_secrets_in_code(self):
        """Check that no secrets are hardcoded in code"""
        patterns = [
            (r'sk_test_[a-zA-Z0-9]{24,}', 'Stripe test key'),
            (r'sk_live_[a-zA-Z0-9]{24,}', 'Stripe live key'),
            (r'AKIA[0-9A-Z]{16}', 'AWS access key'),
            (r'postgres://[^:]+:[^@]+@', 'PostgreSQL credentials'),
            (r'redis://[^:]+:[^@]+@', 'Redis credentials'),
        ]
        
        found_secrets = []
        
        # Check all Python files
        for file_path in self.root_dir.rglob("*.py"):
            # Skip virtual environments and migrations
            if "venv" in str(file_path) or "alembic/versions" in str(file_path):
                continue
            
            try:
                content = file_path.read_text()
                for pattern, secret_type in patterns:
                    if re.search(pattern, content):
                        found_secrets.append((file_path, secret_type))
            except Exception:
                pass
        
        # Check .env files are not committed
        for env_file in [".env", ".env.local", ".env.production"]:
            env_path = self.root_dir / env_file
            if env_path.exists():
                result = subprocess.run(
                    ["git", "ls-files", "--error-unmatch", str(env_path)],
                    capture_output=True,
                    cwd=self.root_dir
                )
                if result.returncode == 0:
                    found_secrets.append((env_path, ".env file"))
        
        if found_secrets:
            print("  ❌ Found potential secrets in code:")
            for file_path, secret_type in found_secrets:
                print(f"     - {file_path}: {secret_type}")
            self.results.append(CheckResult(
                name="Hardcoded secrets",
                passed=False,
                message=f"Found {len(found_secrets)} potential secrets in code",
                severity="critical"
            ))
        else:
            print("  ✅ No hardcoded secrets found")
            self.results.append(CheckResult(
                name="Hardcoded secrets",
                passed=True,
                message="No hardcoded secrets found"
            ))
    
    def check_env_files_gitignored(self):
        """Check that .env files are in .gitignore"""
        gitignore_path = self.root_dir / ".gitignore"
        
        if not gitignore_path.exists():
            print("  ❌ No .gitignore file found")
            self.results.append(CheckResult(
                name=".gitignore exists",
                passed=False,
                message=".gitignore file not found",
                severity="high"
            ))
            return
        
        gitignore = gitignore_path.read_text()
        env_patterns = [".env", ".env.local", ".env.production"]
        
        missing = [p for p in env_patterns if p not in gitignore]
        
        if missing:
            print(f"  ❌ .gitignore missing patterns: {', '.join(missing)}")
            if self.auto_fix:
                with gitignore_path.open("a") as f:
                    f.write("\n# Environment files\n")
                    for pattern in missing:
                        f.write(f"{pattern}\n")
                print("  🔧 Auto-fixed: Added patterns to .gitignore")
            self.results.append(CheckResult(
                name=".gitignore completeness",
                passed=False,
                message=f"Missing patterns: {', '.join(missing)}",
                severity="high",
                fixable=True
            ))
        else:
            print("  ✅ .gitignore configured correctly")
            self.results.append(CheckResult(
                name=".gitignore completeness",
                passed=True,
                message=".gitignore configured correctly"
            ))
    
    # ==========================================
    # Configuration Checks
    # ==========================================
    
    def check_cors_configured(self):
        """Check CORS is properly configured"""
        if not BACKEND_AVAILABLE:
            return
        
        try:
            cors_origins = settings.CORS_ORIGINS
            
            # In production, should not allow all origins
            if settings.ENVIRONMENT == "production":
                if "*" in cors_origins or "http://localhost" in cors_origins:
                    print("  ❌ CORS allows unsafe origins in production")
                    self.results.append(CheckResult(
                        name="CORS configuration",
                        passed=False,
                        message="CORS allows unsafe origins in production",
                        severity="high"
                    ))
                    return
            
            print(f"  ✅ CORS configured: {len(cors_origins)} origins")
            self.results.append(CheckResult(
                name="CORS configuration",
                passed=True,
                message=f"CORS configured with {len(cors_origins)} origins"
            ))
        except Exception as e:
            print(f"  ⚠️  Could not check CORS: {e}")
    
    def check_https_enforced(self):
        """Check HTTPS is enforced in production"""
        if not BACKEND_AVAILABLE:
            return
        
        if settings.ENVIRONMENT == "production":
            frontend_url = os.getenv("FRONTEND_URL", "")
            api_url = os.getenv("API_BASE_URL", "")
            
            if not frontend_url.startswith("https://"):
                print("  ❌ FRONTEND_URL does not use HTTPS")
                self.results.append(CheckResult(
                    name="HTTPS enforcement",
                    passed=False,
                    message="FRONTEND_URL does not use HTTPS",
                    severity="critical"
                ))
                return
            
            if not api_url.startswith("https://"):
                print("  ❌ API_BASE_URL does not use HTTPS")
                self.results.append(CheckResult(
                    name="HTTPS enforcement",
                    passed=False,
                    message="API_BASE_URL does not use HTTPS",
                    severity="critical"
                ))
                return
            
            print("  ✅ HTTPS enforced in production")
            self.results.append(CheckResult(
                name="HTTPS enforcement",
                passed=True,
                message="HTTPS enforced in production"
            ))
        else:
            print("  ⏭️  Skipping HTTPS check (not production)")
    
    def check_debug_disabled(self):
        """Check DEBUG mode is disabled in production"""
        if not BACKEND_AVAILABLE:
            return
        
        if settings.ENVIRONMENT == "production" and settings.DEBUG:
            print("  ❌ DEBUG mode is enabled in production!")
            self.results.append(CheckResult(
                name="Debug mode",
                passed=False,
                message="DEBUG is enabled in production",
                severity="critical"
            ))
        else:
            print("  ✅ DEBUG mode configured correctly")
            self.results.append(CheckResult(
                name="Debug mode",
                passed=True,
                message="DEBUG mode configured correctly"
            ))
    
    def check_secret_key_strong(self):
        """Check SECRET_KEY is sufficiently strong"""
        if not BACKEND_AVAILABLE:
            return
        
        secret_key = settings.SECRET_KEY
        
        # Check length
        if len(secret_key) < 32:
            print("  ❌ SECRET_KEY is too short (< 32 characters)")
            self.results.append(CheckResult(
                name="Secret key strength",
                passed=False,
                message="SECRET_KEY is too short",
                severity="critical"
            ))
            return
        
        # Check it's not a default/example value
        weak_keys = ["changeme", "secret", "development", "your-secret-key-here"]
        if any(weak in secret_key.lower() for weak in weak_keys):
            print("  ❌ SECRET_KEY appears to be a default/weak value")
            self.results.append(CheckResult(
                name="Secret key strength",
                passed=False,
                message="SECRET_KEY appears to be weak",
                severity="critical"
            ))
            return
        
        print("  ✅ SECRET_KEY is sufficiently strong")
        self.results.append(CheckResult(
            name="Secret key strength",
            passed=True,
            message="SECRET_KEY is sufficiently strong"
        ))
    
    # ==========================================
    # Code Security Checks
    # ==========================================
    
    def check_no_hardcoded_secrets(self):
        """Additional check for hardcoded API keys/tokens"""
        patterns = {
            r'api_key\s*=\s*["\'][a-zA-Z0-9]{20,}': 'API key',
            r'token\s*=\s*["\'][a-zA-Z0-9]{20,}': 'Auth token',
            r'password\s*=\s*["\'][^"\']{8,}': 'Password',
        }
        
        violations = []
        
        for py_file in (self.root_dir / "backend" / "app").rglob("*.py"):
            try:
                content = py_file.read_text()
                for pattern, secret_type in patterns.items():
                    matches = re.finditer(pattern, content, re.IGNORECASE)
                    for match in matches:
                        # Skip if it's a comment or example
                        line = content[max(0, match.start()-100):match.start()]
                        if "#" in line or "example" in line.lower():
                            continue
                        violations.append((py_file, secret_type))
            except Exception:
                pass
        
        if violations:
            print(f"  ❌ Found {len(violations)} potential hardcoded secrets")
            self.results.append(CheckResult(
                name="Hardcoded credentials",
                passed=False,
                message=f"Found {len(violations)} potential hardcoded secrets",
                severity="high"
            ))
        else:
            print("  ✅ No hardcoded credentials found")
            self.results.append(CheckResult(
                name="Hardcoded credentials",
                passed=True,
                message="No hardcoded credentials found"
            ))
    
    def check_sql_injection_safety(self):
        """Check for potential SQL injection vulnerabilities"""
        unsafe_patterns = [
            r'\.execute\([f"][^"]+".*\)',  # f-string in execute
            r'\.execute\([^)]*\+[^)]*\)',  # String concatenation
            r'\.execute\([^)]*%[^)]*\)',   # % formatting
        ]
        
        violations = []
        
        for py_file in (self.root_dir / "backend" / "app").rglob("*.py"):
            try:
                content = py_file.read_text()
                for pattern in unsafe_patterns:
                    if re.search(pattern, content):
                        violations.append(py_file)
                        break
            except Exception:
                pass
        
        if violations:
            print(f"  ⚠️  Found {len(violations)} files with potential SQL injection risks")
            print("     (Manual review recommended)")
            self.results.append(CheckResult(
                name="SQL injection safety",
                passed=False,
                message=f"Found {len(violations)} potential SQL injection risks",
                severity="high"
            ))
        else:
            print("  ✅ No obvious SQL injection risks found")
            self.results.append(CheckResult(
                name="SQL injection safety",
                passed=True,
                message="No obvious SQL injection risks found"
            ))
    
    def check_xss_protection(self):
        """Check for XSS protection measures"""
        # Check if response sanitization is implemented
        sanitization_files = [
            self.root_dir / "backend" / "app" / "core" / "sanitization.py",
            self.root_dir / "backend" / "app" / "utils" / "sanitization.py",
        ]
        
        found = any(f.exists() for f in sanitization_files)
        
        if found:
            print("  ✅ XSS sanitization module found")
            self.results.append(CheckResult(
                name="XSS protection",
                passed=True,
                message="XSS sanitization module found"
            ))
        else:
            print("  ⚠️  No XSS sanitization module found (manual review recommended)")
            self.results.append(CheckResult(
                name="XSS protection",
                passed=False,
                message="No XSS sanitization module found",
                severity="medium"
            ))
    
    # ==========================================
    # Dependency Checks
    # ==========================================
    
    def check_vulnerable_dependencies(self):
        """Check for known vulnerabilities in dependencies"""
        # Check Python dependencies
        try:
            result = subprocess.run(
                ["pip-audit", "--desc", "on"],
                capture_output=True,
                text=True,
                cwd=self.root_dir / "backend"
            )
            
            if "No known vulnerabilities found" in result.stdout:
                print("  ✅ No vulnerable Python dependencies")
                self.results.append(CheckResult(
                    name="Python dependencies",
                    passed=True,
                    message="No vulnerable dependencies found"
                ))
            else:
                print("  ❌ Found vulnerable Python dependencies")
                print(result.stdout)
                self.results.append(CheckResult(
                    name="Python dependencies",
                    passed=False,
                    message="Found vulnerable dependencies",
                    severity="high"
                ))
        except FileNotFoundError:
            print("  ⚠️  pip-audit not installed, skipping dependency check")
            print("     Install: pip install pip-audit")
        
        # Check npm dependencies
        npm_audit_file = self.root_dir / "frontend" / "package.json"
        if npm_audit_file.exists():
            try:
                result = subprocess.run(
                    ["npm", "audit", "--json"],
                    capture_output=True,
                    text=True,
                    cwd=self.root_dir / "frontend"
                )
                
                audit_data = json.loads(result.stdout)
                vulnerabilities = audit_data.get("metadata", {}).get("vulnerabilities", {})
                total = sum(vulnerabilities.values())
                
                if total == 0:
                    print("  ✅ No vulnerable npm dependencies")
                    self.results.append(CheckResult(
                        name="npm dependencies",
                        passed=True,
                        message="No vulnerable dependencies found"
                    ))
                else:
                    print(f"  ❌ Found {total} vulnerable npm dependencies")
                    self.results.append(CheckResult(
                        name="npm dependencies",
                        passed=False,
                        message=f"Found {total} vulnerable dependencies",
                        severity="high"
                    ))
            except Exception as e:
                print(f"  ⚠️  Could not check npm dependencies: {e}")
    
    # ==========================================
    # Infrastructure Checks
    # ==========================================
    
    def check_rate_limiting(self):
        """Check if rate limiting is implemented"""
        rate_limit_files = [
            self.root_dir / "backend" / "app" / "core" / "rate_limit.py",
            self.root_dir / "backend" / "app" / "middleware" / "rate_limit.py",
        ]
        
        found = any(f.exists() for f in rate_limit_files)
        
        if found:
            print("  ✅ Rate limiting module found")
            self.results.append(CheckResult(
                name="Rate limiting",
                passed=True,
                message="Rate limiting module found"
            ))
        else:
            print("  ⚠️  No rate limiting module found")
            self.results.append(CheckResult(
                name="Rate limiting",
                passed=False,
                message="No rate limiting module found",
                severity="medium"
            ))
    
    def check_encryption_configured(self):
        """Check encryption is configured for sensitive data"""
        if not BACKEND_AVAILABLE:
            return
        
        encryption_key = os.getenv("ENCRYPTION_KEY")
        
        if not encryption_key:
            print("  ❌ ENCRYPTION_KEY not set")
            self.results.append(CheckResult(
                name="Encryption configuration",
                passed=False,
                message="ENCRYPTION_KEY not set",
                severity="critical"
            ))
            return
        
        # Check encryption module exists
        encryption_files = [
            self.root_dir / "backend" / "app" / "utils" / "encryption.py",
            self.root_dir / "backend" / "app" / "core" / "encryption.py",
        ]
        
        if any(f.exists() for f in encryption_files):
            print("  ✅ Encryption module configured")
            self.results.append(CheckResult(
                name="Encryption configuration",
                passed=True,
                message="Encryption module configured"
            ))
        else:
            print("  ⚠️  Encryption key set but no module found")
            self.results.append(CheckResult(
                name="Encryption configuration",
                passed=False,
                message="Encryption key set but no module found",
                severity="medium"
            ))
    
    # ==========================================
    # Summary
    # ==========================================
    
    def _print_summary(self):
        """Print summary of all checks"""
        print("\n" + "=" * 60)
        print("📊 SECURITY CHECK SUMMARY")
        print("=" * 60)
        
        # Count by severity
        critical_failed = [r for r in self.results if not r.passed and r.severity == "critical"]
        high_failed = [r for r in self.results if not r.passed and r.severity == "high"]
        medium_failed = [r for r in self.results if not r.passed and r.severity == "medium"]
        low_failed = [r for r in self.results if not r.passed and r.severity == "low"]
        
        passed = [r for r in self.results if r.passed]
        
        print(f"\n✅ Passed: {len(passed)}")
        if critical_failed:
            print(f"🔴 Critical failures: {len(critical_failed)}")
        if high_failed:
            print(f"🟠 High severity: {len(high_failed)}")
        if medium_failed:
            print(f"🟡 Medium severity: {len(medium_failed)}")
        if low_failed:
            print(f"🔵 Low severity: {len(low_failed)}")
        
        # Print failed checks
        if critical_failed or high_failed:
            print("\n⚠️  CRITICAL/HIGH SEVERITY ISSUES:")
            for result in critical_failed + high_failed:
                print(f"   • {result.name}: {result.message}")
        
        # Overall result
        all_passed = all(r.passed for r in self.results)
        print("\n" + "=" * 60)
        if all_passed:
            print("✅ ALL SECURITY CHECKS PASSED - Safe to deploy")
        elif critical_failed:
            print("🔴 CRITICAL ISSUES FOUND - DO NOT DEPLOY")
        else:
            print("⚠️  SOME ISSUES FOUND - Review before deploying")
        print("=" * 60 + "\n")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run security checks")
    parser.add_argument("--fix", action="store_true", help="Auto-fix issues where possible")
    args = parser.parse_args()
    
    checker = SecurityChecker(auto_fix=args.fix)
    success = checker.run_all_checks()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
