"""
Universal Code Analyzer - regex-based static analysis that works for ANY programming language.
This is the fallback for non-Python code and is always applied as a supplementary check.
"""
import re
from typing import List, Dict


DANGEROUS_FUNCTIONS = [
    # All languages
    (r"\beval\s*\(", "Dangerous eval() call", "Critical"),
    (r"\bexec\s*\(", "Dangerous exec() call", "Critical"),
    (r"\bsystem\s*\(", "System command execution: potential OS injection", "High"),
    (r"\bshell_exec\s*\(", "PHP shell_exec: potential OS injection", "Critical"),
    (r"\bpopen\s*\(", "Process opening: potential security risk", "High"),
    (r"\bpassthru\s*\(", "passthru(): potential OS injection", "Critical"),
    (r"\bexec\s*\(", "exec() call detected", "High"),
    (r"Runtime\.exec\s*\(", "Java Runtime.exec: OS injection risk", "High"),
    (r"Process\.Start\s*\(", "External process start: OS injection risk", "High"),
    # SQL injection signals
    (r"""[\"'].*SELECT.*\+""", "String concatenation in SQL query: SQL injection risk", "High"),
    (r"""[\"'].*INSERT.*\+""", "String concatenation in SQL query: SQL injection risk", "High"),
]

HARDCODED_SECRET_PATTERNS = [
    (r"""(?i)(password|passwd|secret|api_key|apikey|token|private_key|auth_key)\s*[=:]\s*['"][^'"]{4,}['"]""",
     "Hardcoded secret/credential detected", "High"),
    (r"""(?i)-----BEGIN (RSA|DSA|EC|OPENSSH) PRIVATE KEY-----""",
     "Private key detected in source code", "Critical"),
]

SECURITY_PATTERNS = DANGEROUS_FUNCTIONS + HARDCODED_SECRET_PATTERNS

PERFORMANCE_PATTERNS = [
    (r"for\s*\(.*for\s*\(.*for\s*\(", "Triple nested loop detected O(N^3): consider optimization", "High"),
    (r"for\s*\(.*for\s*\(", "Nested loop detected (O(N^2)): consider optimization", "Medium"),
    (r"while\s*\(\s*true\s*\)|while\s*1\s*:", "Potential infinite loop detected", "High"),
    (r"\.sort\(\).*\.sort\(\).*\.sort\(\)", "Multiple sorts: merge into single operation", "Medium"),
]

LOGIC_PATTERNS = [
    (r"\bif\s*\(\s*(true|True|1)\s*\)", "Constant if-condition (always true)", "Medium"),
    (r"\bif\s*\(\s*(false|False|0)\s*\)", "Constant if-condition (always false - unreachable code)", "Medium"),
    (r"\bif\s+True\s*:", "Constant if-condition (always true)", "Medium"),
    (r"\bif\s+False\s*:", "Constant if-condition (always false - unreachable code)", "Low"),
    (r"TODO|FIXME|HACK|XXX", "Unresolved TODO / FIXME in code", "Low"),
]

SYNTAX_PATTERNS = [
    (r";{2,}", "Consecutive semicolons (likely leftover debug code)", "Low"),
    (r"\t", "Tab character found: prefer consistent spaces for indentation", "Low"),
]


def scan_with_patterns(code: str, patterns: List, agent_name: str) -> List[Dict]:
    issues = []
    lines = code.splitlines()
    for pattern, message, severity in patterns:
        for lineno, line in enumerate(lines, start=1):
            if re.search(pattern, line):
                issues.append({
                    "type": message.split(":")[0].strip(),
                    "severity": severity,
                    "message": message,
                    "line": lineno,
                    "suggestion": f"Review this code for potential {agent_name} issues."
                })
                break  # Only report once per pattern
    return issues


def analyze_security(code: str) -> List[Dict]:
    return scan_with_patterns(code, SECURITY_PATTERNS, "security")


def analyze_performance(code: str) -> List[Dict]:
    return scan_with_patterns(code, PERFORMANCE_PATTERNS, "performance")


def analyze_logic(code: str) -> List[Dict]:
    return scan_with_patterns(code, LOGIC_PATTERNS, "logic")


def analyze_syntax(code: str) -> List[Dict]:
    return scan_with_patterns(code, SYNTAX_PATTERNS, "syntax")
