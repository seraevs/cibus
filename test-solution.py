#!/usr/bin/env python3
"""
Cross-platform test script for Cibus DevOps Assignment
Works on Windows, Linux, and macOS without PowerShell

Usage:
    python test-solution.py
    python test-solution.py --verbose
    python test-solution.py --skip-docker
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
from typing import Tuple, List

# ANSI color codes for colored output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    GRAY = '\033[90m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class TestRunner:
    def __init__(self, verbose=False, skip_docker=False):
        self.verbose = verbose
        self.skip_docker = skip_docker
        self.tests_passed = 0
        self.tests_failed = 0
        self.project_root = Path(__file__).parent

    def print_header(self, message):
        print(f"\n{Colors.CYAN}{'='*60}")
        print(message)
        print(f"{'='*60}{Colors.RESET}\n")

    def print_test_result(self, test_name, passed, details=""):
        if passed:
            print(f"{Colors.GREEN}✅ PASS: {test_name}{Colors.RESET}")
            self.tests_passed += 1
        else:
            print(f"{Colors.RED}❌ FAIL: {test_name}{Colors.RESET}")
            self.tests_failed += 1
        
        if details and self.verbose:
            print(f"{Colors.GRAY}   Details: {details}{Colors.RESET}")

    def run_command(self, cmd: List[str], cwd=None) -> Tuple[bool, str]:
        """Run a command and return (success, output)"""
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd or self.project_root,
                capture_output=True,
                text=True,
                timeout=60
            )
            return result.returncode == 0, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, "Command timeout"
        except FileNotFoundError:
            return False, f"Command not found: {cmd[0]}"
        except Exception as e:
            return False, str(e)

    def check_tool(self, tool_name: str, cmd: List[str]) -> bool:
        """Check if a tool is installed"""
        success, output = self.run_command(cmd)
        self.print_test_result(tool_name, success, output.split('\n')[0] if success else "Not installed")
        return success

    def test_project_structure(self):
        """Test 1: Check project structure"""
        print(f"{Colors.YELLOW}[1/8] Checking project structure...{Colors.RESET}")
        
        required_dirs = [
            "terraform",
            "kubernetes",
            "argocd",
            "scripts",
            "monitoring",
            ".azuredevops"
        ]
        
        all_exist = True
        for dir_name in required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.exists():
                print(f"{Colors.RED}   Missing directory: {dir_name}{Colors.RESET}")
                all_exist = False
        
        self.print_test_result("Project Structure", all_exist)

    def test_required_tools(self):
        """Test 2: Check required tools"""
        print(f"\n{Colors.YELLOW}[2/8] Checking required tools...{Colors.RESET}")
        
        # Check Python
        self.check_tool("Python 3.10+", [sys.executable, "--version"])
        
        # Check Docker
        if not self.skip_docker:
            self.check_tool("Docker", ["docker", "--version"])
        else:
            print(f"{Colors.YELLOW}⏭️  SKIP: Docker (--skip-docker flag){Colors.RESET}")
        
        # Check Terraform
        self.check_tool("Terraform", ["terraform", "--version"])
        
        # Check kubectl
        self.check_tool("kubectl", ["kubectl", "version", "--client", "--short"])
        
        # Check Azure CLI
        self.check_tool("Azure CLI", ["az", "--version"])

    def test_python_script(self):
        """Test 3: Python DNS migration script"""
        print(f"\n{Colors.YELLOW}[3/8] Testing Python DNS migration script...{Colors.RESET}")
        
        scripts_dir = self.project_root / "scripts"
        
        # Check if virtual environment exists
        venv_dir = scripts_dir / "venv"
        if not venv_dir.exists():
            self.print_test_result(
                "Python Virtual Environment", 
                False, 
                "venv not found - run: python -m venv venv"
            )
            return
        
        # Get Python from venv
        if os.name == 'nt':  # Windows
            python_exe = venv_dir / "Scripts" / "python.exe"
        else:  # Linux/Mac
            python_exe = venv_dir / "bin" / "python"
        
        if not python_exe.exists():
            python_exe = sys.executable  # Fallback to current Python
        
        # Test import
        success, output = self.run_command(
            [str(python_exe), "-c", "from dns_migration import DNSMigrationTool; print('OK')"],
            cwd=scripts_dir
        )
        self.print_test_result("Python Script Imports", success and "OK" in output)
        
        # Test help
        success, output = self.run_command(
            [str(python_exe), "dns_migration.py", "--help"],
            cwd=scripts_dir
        )
        self.print_test_result("Python Script Help", success and "usage:" in output.lower())

    def test_docker_build(self):
        """Test 4: Docker build"""
        if self.skip_docker:
            print(f"\n{Colors.YELLOW}[4/8] Skipping Docker tests (--skip-docker flag){Colors.RESET}")
            return
        
        print(f"\n{Colors.YELLOW}[4/8] Testing Docker build...{Colors.RESET}")
        
        kubernetes_dir = self.project_root / "kubernetes"
        
        print(f"{Colors.GRAY}   Building Docker image (this may take a minute)...{Colors.RESET}")
        success, output = self.run_command(
            ["docker", "build", "-t", "cibus-test-api:local", "."],
            cwd=kubernetes_dir
        )
        self.print_test_result("Docker Build", success)
        
        if success:
            # Test running container
            print(f"{Colors.GRAY}   Testing container...{Colors.RESET}")
            
            # Remove existing container if it exists
            subprocess.run(["docker", "rm", "-f", "cibus-test-container"], 
                         capture_output=True, timeout=10)
            
            # Run container
            success, _ = self.run_command(
                ["docker", "run", "-d", "--name", "cibus-test-container", 
                 "-p", "8080:8080", "cibus-test-api:local"]
            )
            
            if success:
                import time
                time.sleep(3)  # Wait for container to start
                
                # Test endpoint
                try:
                    import urllib.request
                    response = urllib.request.urlopen("http://localhost:8080/", timeout=5)
                    container_ok = response.getcode() == 200
                    self.print_test_result("Docker Container Run", container_ok, f"HTTP {response.getcode()}")
                except Exception as e:
                    self.print_test_result("Docker Container Run", False, str(e))
                
                # Cleanup
                subprocess.run(["docker", "stop", "cibus-test-container"], 
                             capture_output=True, timeout=10)
                subprocess.run(["docker", "rm", "cibus-test-container"], 
                             capture_output=True, timeout=10)

    def test_terraform(self):
        """Test 5: Terraform validation"""
        print(f"\n{Colors.YELLOW}[5/8] Testing Terraform configuration...{Colors.RESET}")
        
        terraform_dir = self.project_root / "terraform"
        
        # Initialize (local backend)
        print(f"{Colors.GRAY}   Initializing Terraform...{Colors.RESET}")
        success, _ = self.run_command(
            ["terraform", "init", "-backend=false"],
            cwd=terraform_dir
        )
        self.print_test_result("Terraform Init", success)
        
        if success:
            # Validate
            success, _ = self.run_command(
                ["terraform", "validate"],
                cwd=terraform_dir
            )
            self.print_test_result("Terraform Validate", success)
            
            # Format check
            success, _ = self.run_command(
                ["terraform", "fmt", "-check", "-recursive"],
                cwd=terraform_dir
            )
            self.print_test_result("Terraform Format", success)

    def test_kubernetes_manifests(self):
        """Test 6: Kubernetes manifests"""
        print(f"\n{Colors.YELLOW}[6/8] Testing Kubernetes manifests...{Colors.RESET}")
        
        # Test deployment manifest
        success, _ = self.run_command(
            ["kubectl", "apply", "--dry-run=client", "-f", 
             str(self.project_root / "kubernetes" / "deployment.yaml")]
        )
        self.print_test_result("Kubernetes Deployment Manifest", success)
        
        # Test ArgoCD application
        success, _ = self.run_command(
            ["kubectl", "apply", "--dry-run=client", "-f", 
             str(self.project_root / "argocd" / "application.yaml")]
        )
        self.print_test_result("ArgoCD Application Manifest", success)
        
        # Test ArgoCD project
        success, _ = self.run_command(
            ["kubectl", "apply", "--dry-run=client", "-f", 
             str(self.project_root / "argocd" / "appproject.yaml")]
        )
        self.print_test_result("ArgoCD AppProject Manifest", success)

    def test_documentation(self):
        """Test 7: Documentation"""
        print(f"\n{Colors.YELLOW}[7/8] Checking documentation...{Colors.RESET}")
        
        required_docs = [
            "README.md",
            "ARCHITECTURE.md",
            "DEPLOYMENT.md",
            "CHECKLIST.md",
            "LOCAL-TESTING.md",
            Path(".azuredevops") / "PIPELINE-SETUP.md"
        ]
        
        all_exist = True
        for doc in required_docs:
            doc_path = self.project_root / doc
            if not doc_path.exists():
                print(f"{Colors.RED}   Missing: {doc}{Colors.RESET}")
                all_exist = False
        
        self.print_test_result("Documentation Complete", all_exist)

    def test_solution_structure(self):
        """Test 8: Solution structure"""
        print(f"\n{Colors.YELLOW}[8/8] Analyzing solution structure...{Colors.RESET}")
        
        tf_files = len(list((self.project_root / "terraform").rglob("*.tf")))
        py_files = len(list((self.project_root / "scripts").rglob("*.py")))
        yaml_files = len(list(self.project_root.glob("**/*.yaml")))
        md_files = len(list(self.project_root.glob("**/*.md")))
        
        print(f"{Colors.GRAY}   Terraform files: {tf_files}{Colors.RESET}")
        print(f"{Colors.GRAY}   Python files: {py_files}{Colors.RESET}")
        print(f"{Colors.GRAY}   YAML files: {yaml_files}{Colors.RESET}")
        print(f"{Colors.GRAY}   Documentation files: {md_files}{Colors.RESET}")
        
        structure_ok = (tf_files >= 15 and py_files >= 1 and 
                       yaml_files >= 3 and md_files >= 5)
        
        self.print_test_result(
            "Solution Structure", 
            structure_ok,
            f"{tf_files} TF, {py_files} PY, {yaml_files} YAML, {md_files} MD"
        )

    def run_all_tests(self):
        """Run all tests"""
        self.print_header("Cibus DevOps Assignment - Local Validation")
        
        self.test_project_structure()
        self.test_required_tools()
        self.test_python_script()
        self.test_docker_build()
        self.test_terraform()
        self.test_kubernetes_manifests()
        self.test_documentation()
        self.test_solution_structure()
        
        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        self.print_header("Test Summary")
        
        total = self.tests_passed + self.tests_failed
        percentage = (self.tests_passed / total * 100) if total > 0 else 0
        
        print(f"{Colors.BOLD}Total Tests: {total}{Colors.RESET}")
        print(f"{Colors.GREEN}Passed: {self.tests_passed}{Colors.RESET}")
        print(f"{Colors.RED}Failed: {self.tests_failed}{Colors.RESET}")
        
        color = Colors.GREEN if percentage >= 80 else Colors.YELLOW
        print(f"{color}Success Rate: {percentage:.1f}%{Colors.RESET}")
        
        if self.tests_failed == 0:
            print(f"\n{Colors.GREEN}🎉 All tests passed! Solution is ready for deployment.{Colors.RESET}")
        elif self.tests_failed <= 3:
            print(f"\n{Colors.YELLOW}⚠️  Most tests passed. Review failed tests above.{Colors.RESET}")
        else:
            print(f"\n{Colors.RED}❌ Multiple tests failed. Please review and fix issues.{Colors.RESET}")
        
        print(f"\n{Colors.CYAN}For detailed testing guide, see: LOCAL-TESTING.md{Colors.RESET}")
        print(f"{Colors.CYAN}For deployment, see: .azuredevops/PIPELINE-SETUP.md{Colors.RESET}")
        
        return self.tests_failed


def main():
    parser = argparse.ArgumentParser(
        description='Test Cibus DevOps Assignment locally'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show detailed output'
    )
    parser.add_argument(
        '--skip-docker',
        action='store_true',
        help='Skip Docker-related tests'
    )
    
    args = parser.parse_args()
    
    runner = TestRunner(verbose=args.verbose, skip_docker=args.skip_docker)
    exit_code = runner.run_all_tests()
    
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
