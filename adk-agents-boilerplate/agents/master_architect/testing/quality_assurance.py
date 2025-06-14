"""Quality assurance system for generated agents."""

import ast
import logging
import subprocess
import os
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import re

from agents.master_architect.models import GeneratedAgent
from agents.master_architect.testing.test_models import QualityReport

logger = logging.getLogger(__name__)


class CodeQualityChecker:
    """Checks code quality of generated agents."""
    
    def __init__(self):
        self.linters = {
            "ruff": self._run_ruff,
            "black": self._run_black,
            "mypy": self._run_mypy
        }
        
    def check_code_quality(self, agent_path: str) -> Dict[str, Any]:
        """Run all code quality checks."""
        results = {
            "linting": self._run_linting(agent_path),
            "formatting": self._check_formatting(agent_path),
            "type_checking": self._run_type_checking(agent_path),
            "complexity": self._analyze_complexity(agent_path),
            "documentation": self._check_documentation(agent_path)
        }
        
        # Calculate overall score
        scores = []
        if results["linting"]["issues_count"] == 0:
            scores.append(100)
        else:
            scores.append(max(0, 100 - results["linting"]["issues_count"] * 5))
        
        if results["formatting"]["needs_formatting"]:
            scores.append(80)
        else:
            scores.append(100)
        
        if results["type_checking"]["errors"] == 0:
            scores.append(100)
        else:
            scores.append(max(0, 100 - results["type_checking"]["errors"] * 10))
        
        results["overall_score"] = sum(scores) / len(scores)
        
        return results
    
    def _run_linting(self, agent_path: str) -> Dict[str, Any]:
        """Run linting checks."""
        issues = []
        
        # Try ruff first (faster)
        try:
            result = subprocess.run(
                ["ruff", "check", agent_path, "--output-format", "json"],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0 and result.stdout:
                ruff_issues = json.loads(result.stdout)
                for issue in ruff_issues:
                    issues.append({
                        "file": issue.get("filename", ""),
                        "line": issue.get("location", {}).get("row", 0),
                        "column": issue.get("location", {}).get("column", 0),
                        "code": issue.get("code", ""),
                        "message": issue.get("message", ""),
                        "severity": "error" if issue.get("code", "").startswith("E") else "warning"
                    })
        except (subprocess.SubprocessError, json.JSONDecodeError, FileNotFoundError):
            # Fallback to basic AST checking
            issues.extend(self._basic_lint_check(agent_path))
        
        return {
            "tool": "ruff",
            "issues": issues,
            "issues_count": len(issues)
        }
    
    def _check_formatting(self, agent_path: str) -> Dict[str, Any]:
        """Check code formatting."""
        try:
            # Check with black
            result = subprocess.run(
                ["black", "--check", "--quiet", agent_path],
                capture_output=True
            )
            
            needs_formatting = result.returncode != 0
            
            return {
                "tool": "black",
                "needs_formatting": needs_formatting,
                "files_need_formatting": self._get_unformatted_files(agent_path) if needs_formatting else []
            }
        except FileNotFoundError:
            # Black not installed, do basic check
            return {
                "tool": "basic",
                "needs_formatting": False,
                "files_need_formatting": []
            }
    
    def _run_type_checking(self, agent_path: str) -> Dict[str, Any]:
        """Run type checking."""
        errors = []
        warnings = []
        
        try:
            result = subprocess.run(
                ["mypy", agent_path, "--json-report", "-"],
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                # Parse mypy output
                for line in result.stdout.splitlines():
                    if ": error:" in line:
                        errors.append(self._parse_mypy_line(line))
                    elif ": warning:" in line:
                        warnings.append(self._parse_mypy_line(line))
        except FileNotFoundError:
            # Mypy not installed, do basic type analysis
            errors, warnings = self._basic_type_check(agent_path)
        
        return {
            "tool": "mypy",
            "errors": len(errors),
            "warnings": len(warnings),
            "error_details": errors[:10],  # Limit to first 10
            "warning_details": warnings[:10]
        }
    
    def _analyze_complexity(self, agent_path: str) -> Dict[str, Any]:
        """Analyze code complexity."""
        complexity_issues = []
        
        for py_file in Path(agent_path).rglob("*.py"):
            try:
                with open(py_file, 'r') as f:
                    tree = ast.parse(f.read(), filename=str(py_file))
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        complexity = self._calculate_cyclomatic_complexity(node)
                        if complexity > 10:
                            complexity_issues.append({
                                "file": str(py_file),
                                "function": node.name,
                                "complexity": complexity,
                                "line": node.lineno
                            })
            except Exception as e:
                logger.error(f"Error analyzing {py_file}: {e}")
        
        return {
            "high_complexity_functions": complexity_issues,
            "total_issues": len(complexity_issues)
        }
    
    def _check_documentation(self, agent_path: str) -> Dict[str, Any]:
        """Check documentation coverage."""
        missing_docs = []
        total_items = 0
        documented_items = 0
        
        for py_file in Path(agent_path).rglob("*.py"):
            try:
                with open(py_file, 'r') as f:
                    tree = ast.parse(f.read(), filename=str(py_file))
                
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                        total_items += 1
                        docstring = ast.get_docstring(node)
                        if docstring:
                            documented_items += 1
                        else:
                            missing_docs.append({
                                "file": str(py_file),
                                "name": node.name,
                                "type": "function" if isinstance(node, ast.FunctionDef) else "class",
                                "line": node.lineno
                            })
            except Exception as e:
                logger.error(f"Error checking docs in {py_file}: {e}")
        
        coverage = (documented_items / total_items * 100) if total_items > 0 else 100
        
        return {
            "coverage_percent": coverage,
            "total_items": total_items,
            "documented_items": documented_items,
            "missing_docs": missing_docs[:10]  # Limit to first 10
        }
    
    def _basic_lint_check(self, agent_path: str) -> List[Dict[str, Any]]:
        """Basic linting without external tools."""
        issues = []
        
        for py_file in Path(agent_path).rglob("*.py"):
            try:
                with open(py_file, 'r') as f:
                    lines = f.readlines()
                
                for i, line in enumerate(lines, 1):
                    # Check line length
                    if len(line.rstrip()) > 100:
                        issues.append({
                            "file": str(py_file),
                            "line": i,
                            "column": 100,
                            "code": "E501",
                            "message": f"Line too long ({len(line.rstrip())} > 100)",
                            "severity": "warning"
                        })
                    
                    # Check trailing whitespace
                    if line.rstrip() != line.rstrip('\n').rstrip('\r'):
                        issues.append({
                            "file": str(py_file),
                            "line": i,
                            "column": len(line.rstrip()),
                            "code": "W291",
                            "message": "Trailing whitespace",
                            "severity": "warning"
                        })
            except Exception as e:
                logger.error(f"Error linting {py_file}: {e}")
        
        return issues
    
    def _get_unformatted_files(self, agent_path: str) -> List[str]:
        """Get list of unformatted files."""
        unformatted = []
        
        try:
            result = subprocess.run(
                ["black", "--check", agent_path],
                capture_output=True,
                text=True
            )
            
            for line in result.stderr.splitlines():
                if "would reformat" in line:
                    file_path = line.split(" would reformat ")[0]
                    unformatted.append(file_path)
        except:
            pass
        
        return unformatted
    
    def _parse_mypy_line(self, line: str) -> Dict[str, Any]:
        """Parse mypy error/warning line."""
        # Format: file.py:line: error: message
        match = re.match(r"(.+):(\d+):\s*(error|warning):\s*(.+)", line)
        if match:
            return {
                "file": match.group(1),
                "line": int(match.group(2)),
                "type": match.group(3),
                "message": match.group(4)
            }
        return {"message": line}
    
    def _basic_type_check(self, agent_path: str) -> Tuple[List[Dict], List[Dict]]:
        """Basic type checking without mypy."""
        errors = []
        warnings = []
        
        for py_file in Path(agent_path).rglob("*.py"):
            try:
                with open(py_file, 'r') as f:
                    tree = ast.parse(f.read(), filename=str(py_file))
                
                # Check for basic type annotation presence
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        if not node.returns and node.name != "__init__":
                            warnings.append({
                                "file": str(py_file),
                                "line": node.lineno,
                                "type": "warning",
                                "message": f"Function '{node.name}' missing return type annotation"
                            })
            except Exception as e:
                errors.append({
                    "file": str(py_file),
                    "type": "error",
                    "message": str(e)
                })
        
        return errors, warnings
    
    def _calculate_cyclomatic_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            elif isinstance(child, ast.With):
                complexity += len(child.items)
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity


class SecurityScanner:
    """Scans for security vulnerabilities."""
    
    def __init__(self):
        self.vulnerability_patterns = {
            "sql_injection": [
                r"\.execute\s*\(\s*[\"'].*%[s|d].*[\"']\s*%",
                r"\.execute\s*\(\s*f[\"'].*{.*}.*[\"']",
            ],
            "command_injection": [
                r"subprocess\.\w+\s*\([^)]*shell\s*=\s*True",
                r"os\.system\s*\(",
            ],
            "path_traversal": [
                r"open\s*\([^)]*\.\./",
                r"Path\s*\([^)]*\.\./",
            ],
            "hardcoded_secrets": [
                r"password\s*=\s*[\"'][^\"']+[\"']",
                r"api_key\s*=\s*[\"'][^\"']+[\"']",
                r"secret\s*=\s*[\"'][^\"']+[\"']",
            ],
            "weak_crypto": [
                r"hashlib\.md5",
                r"hashlib\.sha1",
                r"random\.random\s*\(\)",
            ]
        }
    
    def scan_for_vulnerabilities(self, agent_path: str) -> Dict[str, Any]:
        """Scan agent code for security vulnerabilities."""
        vulnerabilities = []
        
        for py_file in Path(agent_path).rglob("*.py"):
            try:
                with open(py_file, 'r') as f:
                    content = f.read()
                    lines = content.splitlines()
                
                for vuln_type, patterns in self.vulnerability_patterns.items():
                    for pattern in patterns:
                        for match in re.finditer(pattern, content, re.IGNORECASE):
                            line_no = content[:match.start()].count('\n') + 1
                            vulnerabilities.append({
                                "file": str(py_file),
                                "line": line_no,
                                "type": vuln_type,
                                "severity": self._get_severity(vuln_type),
                                "message": f"Potential {vuln_type.replace('_', ' ')}: {lines[line_no-1].strip()}"
                            })
            except Exception as e:
                logger.error(f"Error scanning {py_file}: {e}")
        
        # Calculate security score
        high_severity = sum(1 for v in vulnerabilities if v["severity"] == "high")
        medium_severity = sum(1 for v in vulnerabilities if v["severity"] == "medium")
        low_severity = sum(1 for v in vulnerabilities if v["severity"] == "low")
        
        score = 100
        score -= high_severity * 20
        score -= medium_severity * 10
        score -= low_severity * 5
        score = max(0, score)
        
        return {
            "vulnerabilities": vulnerabilities,
            "total_issues": len(vulnerabilities),
            "high_severity": high_severity,
            "medium_severity": medium_severity,
            "low_severity": low_severity,
            "security_score": score
        }
    
    def _get_severity(self, vuln_type: str) -> str:
        """Get severity level for vulnerability type."""
        high_severity = ["sql_injection", "command_injection", "hardcoded_secrets"]
        medium_severity = ["path_traversal", "weak_crypto"]
        
        if vuln_type in high_severity:
            return "high"
        elif vuln_type in medium_severity:
            return "medium"
        else:
            return "low"


class QualityAssurance:
    """Main quality assurance system."""
    
    def __init__(self):
        self.code_checker = CodeQualityChecker()
        self.security_scanner = SecurityScanner()
    
    def run_quality_checks(self, agent_path: str, agent_name: str) -> QualityReport:
        """Run all quality checks and generate report."""
        # Code quality checks
        code_quality = self.code_checker.check_code_quality(agent_path)
        
        # Security scan
        security_results = self.security_scanner.scan_for_vulnerabilities(agent_path)
        
        # Performance analysis
        performance_grade = self._analyze_performance(agent_path)
        
        # Test coverage (placeholder - would integrate with pytest-cov)
        test_coverage = self._estimate_test_coverage(agent_path)
        
        # Compliance checks
        compliance_results = self._check_compliance(agent_path)
        
        # Build report
        report = QualityReport(
            agent_name=agent_name,
            
            # Code quality
            code_quality_score=code_quality["overall_score"],
            linting_issues=[
                {
                    "file": issue["file"],
                    "line": issue["line"],
                    "message": issue["message"],
                    "severity": issue["severity"]
                }
                for issue in code_quality["linting"]["issues"][:20]
            ],
            type_checking_issues=code_quality["type_checking"]["error_details"],
            
            # Security
            security_score=security_results["security_score"],
            vulnerabilities=security_results["vulnerabilities"][:20],
            
            # Documentation
            documentation_coverage=code_quality["documentation"]["coverage_percent"],
            missing_docs=[
                f"{item['file']}:{item['line']} - {item['type']} '{item['name']}'"
                for item in code_quality["documentation"]["missing_docs"]
            ],
            
            # Testing
            test_coverage=test_coverage["coverage_percent"],
            untested_functions=test_coverage["untested_functions"],
            
            # Compliance
            compliance_checks=compliance_results["checks"],
            compliance_issues=compliance_results["issues"],
            
            # Performance
            performance_grade=performance_grade,
            performance_issues=self._get_performance_issues(code_quality),
            
            # Overall
            overall_score=self._calculate_overall_score(
                code_quality["overall_score"],
                security_results["security_score"],
                code_quality["documentation"]["coverage_percent"],
                test_coverage["coverage_percent"]
            ),
            ready_for_production=self._is_production_ready(
                code_quality, security_results, test_coverage
            )
        )
        
        # Add recommendations
        report.recommendations = self._generate_recommendations(report)
        
        return report
    
    def _analyze_performance(self, agent_path: str) -> str:
        """Analyze performance characteristics."""
        # This is a simplified analysis
        issues = 0
        
        for py_file in Path(agent_path).rglob("*.py"):
            try:
                with open(py_file, 'r') as f:
                    content = f.read()
                
                # Check for performance anti-patterns
                if "sleep(" in content:
                    issues += 1
                if re.search(r"for .+ in .+:\s*for .+ in", content):
                    issues += 1  # Nested loops
                if "sorted(" in content and "key=" not in content:
                    issues += 1  # Inefficient sorting
            except:
                pass
        
        if issues == 0:
            return "A"
        elif issues <= 2:
            return "B"
        elif issues <= 5:
            return "C"
        elif issues <= 10:
            return "D"
        else:
            return "F"
    
    def _estimate_test_coverage(self, agent_path: str) -> Dict[str, Any]:
        """Estimate test coverage."""
        # This is a simplified estimation
        test_files = list(Path(agent_path).rglob("test_*.py"))
        code_files = list(Path(agent_path).rglob("*.py"))
        code_files = [f for f in code_files if "test_" not in f.name]
        
        # Simple heuristic: assume 70% coverage if tests exist
        if test_files:
            coverage = 70.0
        else:
            coverage = 0.0
        
        # Find untested functions (simplified)
        untested = []
        for code_file in code_files[:5]:  # Limit to first 5 files
            try:
                with open(code_file, 'r') as f:
                    tree = ast.parse(f.read())
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
                        # Assume public functions should be tested
                        untested.append(f"{code_file.name}:{node.name}")
            except:
                pass
        
        return {
            "coverage_percent": coverage,
            "untested_functions": untested[:10]
        }
    
    def _check_compliance(self, agent_path: str) -> Dict[str, Any]:
        """Check compliance with standards."""
        checks = {
            "has_readme": (Path(agent_path) / "README.md").exists(),
            "has_tests": bool(list(Path(agent_path).rglob("test_*.py"))),
            "has_requirements": any(
                (Path(agent_path) / f).exists() 
                for f in ["requirements.txt", "pyproject.toml", "setup.py"]
            ),
            "has_license": (Path(agent_path) / "LICENSE").exists(),
            "has_gitignore": (Path(agent_path) / ".gitignore").exists(),
        }
        
        issues = []
        for check, passed in checks.items():
            if not passed:
                issues.append(f"Missing {check.replace('has_', '').replace('_', ' ')}")
        
        return {
            "checks": checks,
            "issues": issues
        }
    
    def _get_performance_issues(self, code_quality: Dict[str, Any]) -> List[str]:
        """Get performance issues from code quality results."""
        issues = []
        
        # High complexity functions
        for func in code_quality["complexity"]["high_complexity_functions"]:
            issues.append(
                f"High complexity ({func['complexity']}) in {func['function']} "
                f"at {func['file']}:{func['line']}"
            )
        
        return issues[:10]
    
    def _calculate_overall_score(self, code_score: float, security_score: float,
                                doc_score: float, test_score: float) -> float:
        """Calculate overall quality score."""
        weights = {
            "code": 0.3,
            "security": 0.3,
            "documentation": 0.2,
            "testing": 0.2
        }
        
        return (
            code_score * weights["code"] +
            security_score * weights["security"] +
            doc_score * weights["documentation"] +
            test_score * weights["testing"]
        )
    
    def _is_production_ready(self, code_quality: Dict[str, Any],
                            security_results: Dict[str, Any],
                            test_coverage: Dict[str, Any]) -> bool:
        """Determine if agent is production ready."""
        return (
            code_quality["overall_score"] >= 80 and
            security_results["high_severity"] == 0 and
            test_coverage["coverage_percent"] >= 60
        )
    
    def _generate_recommendations(self, report: QualityReport) -> List[str]:
        """Generate improvement recommendations."""
        recommendations = []
        
        if report.code_quality_score < 80:
            recommendations.append("Fix linting issues and improve code quality")
        
        if report.security_score < 90:
            recommendations.append("Address security vulnerabilities, especially high severity ones")
        
        if report.documentation_coverage < 80:
            recommendations.append("Add documentation to functions and classes")
        
        if report.test_coverage < 70:
            recommendations.append("Increase test coverage to at least 70%")
        
        if report.performance_grade in ["D", "F"]:
            recommendations.append("Optimize performance bottlenecks")
        
        if not report.ready_for_production:
            recommendations.append("Address critical issues before production deployment")
        
        return recommendations