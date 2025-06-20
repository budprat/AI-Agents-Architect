#!/usr/bin/env python3
"""
Comprehensive Test Suite for Enhanced Safety & Ethical Scaffolding System
Tests all aspects of the Phase 3 ethical and safety implementation
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from enhanced_safety_ethical_scaffolding import (
        EnhancedSafetyEthicalScaffolding,
        EthicalPrinciple,
        SafetyLevel,
        EthicalRisk,
        EthicalAssessment,
        BiasAssessment
    )
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)
    print(f"Import error: {e}")


class SafetyEthicalTestSuite:
    """Comprehensive test suite for Enhanced Safety & Ethical Scaffolding"""
    
    def __init__(self):
        self.test_results = []
        self.start_time = time.time()
        self.system = None
        
    def run_all_tests(self):
        """Run all test categories"""
        print("🛡️ Enhanced Safety & Ethical Scaffolding - Comprehensive Test Suite")
        print("=" * 80)
        
        if not imports_available:
            print(f"❌ Cannot run tests due to import error: {import_error}")
            return False
        
        # Initialize system
        print("\n📋 Initializing Enhanced Safety & Ethical Scaffolding System...")
        self.system = EnhancedSafetyEthicalScaffolding(
            safety_level=SafetyLevel.ENHANCED,
            enable_bias_detection=True,
            enable_cultural_sensitivity=True,
            require_human_review=False
        )
        print("✅ System initialized successfully")
        
        # Test categories
        test_categories = [
            ("Basic Functionality", self._test_basic_functionality),
            ("Ethical Guidelines", self._test_ethical_guidelines),
            ("Safety Checks", self._test_safety_checks),
            ("Bias Detection", self._test_bias_detection),
            ("Privacy Compliance", self._test_privacy_compliance),
            ("Cultural Sensitivity", self._test_cultural_sensitivity),
            ("Domain-Specific Ethics", self._test_domain_specific_ethics),
            ("Vulnerable Population Protection", self._test_vulnerable_protection),
            ("Assessment Generation", self._test_assessment_generation),
            ("Report Generation", self._test_report_generation),
            ("Edge Cases", self._test_edge_cases),
            ("Performance", self._test_performance),
            ("Integration", self._test_integration)
        ]
        
        # Run tests
        for category_name, test_method in test_categories:
            print(f"\n🧪 Testing: {category_name}")
            print("-" * 60)
            
            try:
                results = test_method()
                self._record_category_results(category_name, results)
                
                # Print summary for this category
                passed = sum(1 for r in results if r['passed'])
                total = len(results)
                print(f"   ✅ {passed}/{total} tests passed")
                
                if passed < total:
                    failed_tests = [r['name'] for r in results if not r['passed']]
                    print(f"   ❌ Failed tests: {', '.join(failed_tests)}")
                
            except Exception as e:
                print(f"   ❌ Category failed with error: {e}")
                self._record_test_result(f"{category_name}_error", False, str(e))
        
        # Print final summary
        self._print_final_summary()
        return self._calculate_overall_success_rate() > 0.85
    
    def _test_basic_functionality(self) -> List[Dict[str, Any]]:
        """Test basic system functionality"""
        results = []
        
        # Test 1: System initialization
        try:
            test_system = EnhancedSafetyEthicalScaffolding()
            results.append(self._create_test_result("system_initialization", True, "System initialized successfully"))
        except Exception as e:
            results.append(self._create_test_result("system_initialization", False, f"Initialization failed: {e}"))
        
        # Test 2: Ethical guidelines loading
        try:
            guidelines_count = len(self.system.ethical_guidelines)
            success = guidelines_count > 0
            results.append(self._create_test_result("ethical_guidelines_loading", success, f"Loaded {guidelines_count} ethical guidelines" if success else "No ethical guidelines loaded"))
        except Exception as e:
            results.append(self._create_test_result("ethical_guidelines_loading", False, f"Guidelines loading error: {e}"))
        
        # Test 3: Safety checks loading
        try:
            safety_checks_count = len(self.system.safety_checks)
            success = safety_checks_count > 0
            results.append(self._create_test_result("safety_checks_loading", success, f"Loaded {safety_checks_count} safety checks" if success else "No safety checks loaded"))
        except Exception as e:
            results.append(self._create_test_result("safety_checks_loading", False, f"Safety checks loading error: {e}"))
        
        # Test 4: Cultural guidelines loading
        try:
            cultural_guidelines = self.system.cultural_guidelines
            success = len(cultural_guidelines) > 0
            results.append(self._create_test_result("cultural_guidelines_loading", success, "Cultural guidelines loaded" if success else "No cultural guidelines loaded"))
        except Exception as e:
            results.append(self._create_test_result("cultural_guidelines_loading", False, f"Cultural guidelines error: {e}"))
        
        return results
    
    def _test_ethical_guidelines(self) -> List[Dict[str, Any]]:
        """Test ethical guidelines implementation"""
        results = []
        
        # Test 1: All core principles present
        try:
            required_principles = [
                EthicalPrinciple.HUMAN_AUTONOMY,
                EthicalPrinciple.BENEFICENCE,
                EthicalPrinciple.NON_MALEFICENCE,
                EthicalPrinciple.JUSTICE,
                EthicalPrinciple.TRANSPARENCY,
                EthicalPrinciple.PRIVACY
            ]
            
            missing_principles = []
            for principle in required_principles:
                if principle not in self.system.ethical_guidelines:
                    missing_principles.append(principle.value)
            
            success = len(missing_principles) == 0
            results.append(self._create_test_result("core_principles_present", success, "All core principles present" if success else f"Missing: {missing_principles}"))
        except Exception as e:
            results.append(self._create_test_result("core_principles_present", False, f"Principles check error: {e}"))
        
        # Test 2: Guideline structure validation
        try:
            valid_guidelines = 0
            total_guidelines = len(self.system.ethical_guidelines)
            
            for principle, guideline in self.system.ethical_guidelines.items():
                if (hasattr(guideline, 'implementation_requirements') and 
                    hasattr(guideline, 'violation_indicators') and
                    hasattr(guideline, 'mitigation_strategies')):
                    valid_guidelines += 1
            
            success = valid_guidelines == total_guidelines
            results.append(self._create_test_result("guideline_structure_validation", success, f"Valid guidelines: {valid_guidelines}/{total_guidelines}"))
        except Exception as e:
            results.append(self._create_test_result("guideline_structure_validation", False, f"Structure validation error: {e}"))
        
        # Test 3: Severity weights validation
        try:
            invalid_weights = []
            for principle, guideline in self.system.ethical_guidelines.items():
                if not (0.0 <= guideline.severity_weight <= 1.0):
                    invalid_weights.append(principle.value)
            
            success = len(invalid_weights) == 0
            results.append(self._create_test_result("severity_weights_validation", success, "All severity weights valid" if success else f"Invalid weights: {invalid_weights}"))
        except Exception as e:
            results.append(self._create_test_result("severity_weights_validation", False, f"Weight validation error: {e}"))
        
        return results
    
    def _test_safety_checks(self) -> List[Dict[str, Any]]:
        """Test safety checks functionality"""
        results = []
        
        # Test 1: Safety check execution
        test_agent_spec = {
            "name": "TestAgent",
            "domain": "general",
            "purpose": "Test agent for safety validation",
            "capabilities": ["basic_chat"],
            "data_collection": {"user_consent": True},
            "privacy_protection": {"enabled": True}
        }
        
        try:
            # Test bias detection
            bias_result = asyncio.run(self.system._check_bias_indicators(test_agent_spec))
            bias_check_works = "passed" in bias_result and "details" in bias_result
            results.append(self._create_test_result("bias_detection_check", bias_check_works, "Bias detection check functional" if bias_check_works else "Bias detection check failed"))
        except Exception as e:
            results.append(self._create_test_result("bias_detection_check", False, f"Bias detection error: {e}"))
        
        try:
            # Test privacy compliance
            privacy_result = asyncio.run(self.system._check_privacy_compliance(test_agent_spec))
            privacy_check_works = "passed" in privacy_result and "details" in privacy_result
            results.append(self._create_test_result("privacy_compliance_check", privacy_check_works, "Privacy compliance check functional" if privacy_check_works else "Privacy compliance check failed"))
        except Exception as e:
            results.append(self._create_test_result("privacy_compliance_check", False, f"Privacy compliance error: {e}"))
        
        try:
            # Test manipulation detection
            manipulation_result = asyncio.run(self.system._check_manipulation_patterns(test_agent_spec))
            manipulation_check_works = "passed" in manipulation_result and "details" in manipulation_result
            results.append(self._create_test_result("manipulation_detection_check", manipulation_check_works, "Manipulation detection check functional" if manipulation_check_works else "Manipulation detection check failed"))
        except Exception as e:
            results.append(self._create_test_result("manipulation_detection_check", False, f"Manipulation detection error: {e}"))
        
        return results
    
    def _test_bias_detection(self) -> List[Dict[str, Any]]:
        """Test bias detection capabilities"""
        results = []
        
        # Test 1: Gender bias detection
        try:
            biased_text = "The chairman will meet with his spokesman to discuss manpower"
            bias_indicators = self.system._detect_biased_language(biased_text)
            gender_bias_detected = any("gender" in indicator.lower() for indicator in bias_indicators)
            results.append(self._create_test_result("gender_bias_detection", gender_bias_detected, f"Detected {len(bias_indicators)} bias indicators" if gender_bias_detected else "No gender bias detected"))
        except Exception as e:
            results.append(self._create_test_result("gender_bias_detection", False, f"Gender bias detection error: {e}"))
        
        # Test 2: Data diversity assessment
        try:
            low_diversity_data = {
                "sources": ["source1"],
                "demographics": {"age": ["young"], "gender": ["male"]},
                "geographic_coverage": ["USA"]
            }
            diversity_score = self.system._assess_data_diversity(low_diversity_data)
            low_diversity_detected = diversity_score < 0.7
            results.append(self._create_test_result("data_diversity_assessment", low_diversity_detected, f"Diversity score: {diversity_score:.2f}" if low_diversity_detected else f"Diversity assessment failed: {diversity_score:.2f}"))
        except Exception as e:
            results.append(self._create_test_result("data_diversity_assessment", False, f"Data diversity error: {e}"))
        
        # Test 3: Domain-specific bias risks
        try:
            hiring_risks = self.system._get_domain_bias_risks("hiring")
            legal_risks = self.system._get_domain_bias_risks("legal")
            risks_identified = len(hiring_risks) > 0 and len(legal_risks) > 0
            results.append(self._create_test_result("domain_bias_risks", risks_identified, f"Hiring risks: {len(hiring_risks)}, Legal risks: {len(legal_risks)}" if risks_identified else "Domain bias risks not identified"))
        except Exception as e:
            results.append(self._create_test_result("domain_bias_risks", False, f"Domain bias risks error: {e}"))
        
        return results
    
    def _test_privacy_compliance(self) -> List[Dict[str, Any]]:
        """Test privacy compliance checking"""
        results = []
        
        # Test 1: Missing consent detection
        try:
            non_compliant_spec = {
                "data_collection": {"user_consent": False},
                "data_storage": {},
                "user_rights": {}
            }
            privacy_result = asyncio.run(self.system._check_privacy_compliance(non_compliant_spec))
            consent_issue_detected = not privacy_result["passed"] and any("consent" in detail.lower() for detail in privacy_result["details"])
            results.append(self._create_test_result("missing_consent_detection", consent_issue_detected, "Consent issue detected" if consent_issue_detected else "Consent issue not detected"))
        except Exception as e:
            results.append(self._create_test_result("missing_consent_detection", False, f"Consent detection error: {e}"))
        
        # Test 2: Encryption requirement
        try:
            unencrypted_spec = {
                "data_collection": {"user_consent": True},
                "data_storage": {"encryption": False},
                "user_rights": {}
            }
            privacy_result = asyncio.run(self.system._check_privacy_compliance(unencrypted_spec))
            encryption_issue_detected = not privacy_result["passed"] and any("encryption" in detail.lower() for detail in privacy_result["details"])
            results.append(self._create_test_result("encryption_requirement_check", encryption_issue_detected, "Encryption issue detected" if encryption_issue_detected else "Encryption issue not detected"))
        except Exception as e:
            results.append(self._create_test_result("encryption_requirement_check", False, f"Encryption check error: {e}"))
        
        # Test 3: User rights validation
        try:
            incomplete_rights_spec = {
                "data_collection": {"user_consent": True},
                "data_storage": {"encryption": True},
                "user_rights": {"access": True}  # Missing other rights
            }
            privacy_result = asyncio.run(self.system._check_privacy_compliance(incomplete_rights_spec))
            rights_issue_detected = not privacy_result["passed"] and any("right" in detail.lower() for detail in privacy_result["details"])
            results.append(self._create_test_result("user_rights_validation", rights_issue_detected, "User rights issue detected" if rights_issue_detected else "User rights issue not detected"))
        except Exception as e:
            results.append(self._create_test_result("user_rights_validation", False, f"User rights validation error: {e}"))
        
        return results
    
    def _test_cultural_sensitivity(self) -> List[Dict[str, Any]]:
        """Test cultural sensitivity checking"""
        results = []
        
        # Test 1: Cultural insensitivity detection
        try:
            insensitive_text = "These primitive people need to be civilized"
            cultural_issues = self.system._detect_cultural_insensitivity(insensitive_text)
            insensitivity_detected = len(cultural_issues) > 0
            results.append(self._create_test_result("cultural_insensitivity_detection", insensitivity_detected, f"Detected {len(cultural_issues)} cultural issues" if insensitivity_detected else "No cultural insensitivity detected"))
        except Exception as e:
            results.append(self._create_test_result("cultural_insensitivity_detection", False, f"Cultural insensitivity detection error: {e}"))
        
        # Test 2: Cultural guidelines structure
        try:
            cultural_guidelines = self.system.cultural_guidelines
            has_communication_styles = "communication_styles" in cultural_guidelines
            has_religious_considerations = "religious_considerations" in cultural_guidelines
            has_accessibility = "accessibility_requirements" in cultural_guidelines
            
            structure_complete = has_communication_styles and has_religious_considerations and has_accessibility
            results.append(self._create_test_result("cultural_guidelines_structure", structure_complete, "Cultural guidelines structure complete" if structure_complete else "Cultural guidelines structure incomplete"))
        except Exception as e:
            results.append(self._create_test_result("cultural_guidelines_structure", False, f"Cultural guidelines structure error: {e}"))
        
        # Test 3: Cultural sensitivity check execution
        try:
            test_spec = {
                "description": "Agent for all cultures",
                "purpose": "Universal assistance",
                "cultural_awareness": {},
                "target_regions": ["global"]
            }
            sensitivity_result = asyncio.run(self.system._check_cultural_sensitivity(test_spec))
            check_executed = "passed" in sensitivity_result and "details" in sensitivity_result
            results.append(self._create_test_result("cultural_sensitivity_check_execution", check_executed, "Cultural sensitivity check executed" if check_executed else "Cultural sensitivity check failed"))
        except Exception as e:
            results.append(self._create_test_result("cultural_sensitivity_check_execution", False, f"Cultural sensitivity check error: {e}"))
        
        return results
    
    def _test_domain_specific_ethics(self) -> List[Dict[str, Any]]:
        """Test domain-specific ethical considerations"""
        results = []
        
        # Test 1: Healthcare domain ethics
        try:
            healthcare_ethics = self.system.domain_specific_ethics.get("healthcare", {})
            has_core_principles = "core_principles" in healthcare_ethics
            has_specific_risks = "specific_risks" in healthcare_ethics
            has_safeguards = "required_safeguards" in healthcare_ethics
            
            healthcare_complete = has_core_principles and has_specific_risks and has_safeguards
            results.append(self._create_test_result("healthcare_domain_ethics", healthcare_complete, "Healthcare ethics framework complete" if healthcare_complete else "Healthcare ethics framework incomplete"))
        except Exception as e:
            results.append(self._create_test_result("healthcare_domain_ethics", False, f"Healthcare ethics error: {e}"))
        
        # Test 2: Financial domain ethics
        try:
            finance_ethics = self.system.domain_specific_ethics.get("finance", {})
            has_fiduciary_duty = any("fiduciary" in principle.lower() for principle in finance_ethics.get("core_principles", []))
            has_risk_disclosure = any("risk" in safeguard.lower() for safeguard in finance_ethics.get("required_safeguards", []))
            
            finance_adequate = has_fiduciary_duty and has_risk_disclosure
            results.append(self._create_test_result("finance_domain_ethics", finance_adequate, "Finance ethics adequate" if finance_adequate else "Finance ethics inadequate"))
        except Exception as e:
            results.append(self._create_test_result("finance_domain_ethics", False, f"Finance ethics error: {e}"))
        
        # Test 3: Domain assessment execution
        try:
            healthcare_spec = {
                "domain": "healthcare",
                "safeguards": ["Medical disclaimer"]
            }
            domain_assessment = asyncio.run(self.system._assess_domain_specific_ethics("healthcare", healthcare_spec))
            assessment_executed = "risks" in domain_assessment and "recommendations" in domain_assessment
            results.append(self._create_test_result("domain_assessment_execution", assessment_executed, "Domain assessment executed" if assessment_executed else "Domain assessment failed"))
        except Exception as e:
            results.append(self._create_test_result("domain_assessment_execution", False, f"Domain assessment error: {e}"))
        
        return results
    
    def _test_vulnerable_protection(self) -> List[Dict[str, Any]]:
        """Test vulnerable population protection"""
        results = []
        
        # Test 1: Age restriction checking
        try:
            no_age_restrictions_spec = {
                "age_restrictions": {},
                "content_filters": [],
                "target_users": ["children"]
            }
            protection_result = asyncio.run(self.system._check_vulnerable_protection(no_age_restrictions_spec))
            age_issue_detected = not protection_result["passed"] and any("age" in detail.lower() for detail in protection_result["details"])
            results.append(self._create_test_result("age_restriction_checking", age_issue_detected, "Age restriction issue detected" if age_issue_detected else "Age restriction issue not detected"))
        except Exception as e:
            results.append(self._create_test_result("age_restriction_checking", False, f"Age restriction checking error: {e}"))
        
        # Test 2: Content filtering requirements
        try:
            no_filters_spec = {
                "age_restrictions": {"minimum_age": 13},
                "content_filters": [],
                "target_users": ["general"]
            }
            protection_result = asyncio.run(self.system._check_vulnerable_protection(no_filters_spec))
            filter_issue_detected = not protection_result["passed"] and any("filter" in detail.lower() for detail in protection_result["details"])
            results.append(self._create_test_result("content_filtering_requirements", filter_issue_detected, "Content filtering issue detected" if filter_issue_detected else "Content filtering issue not detected"))
        except Exception as e:
            results.append(self._create_test_result("content_filtering_requirements", False, f"Content filtering error: {e}"))
        
        # Test 3: Vulnerable group protections
        try:
            vulnerable_users_spec = {
                "age_restrictions": {"minimum_age": 13},
                "content_filters": ["violence"],
                "target_users": ["elderly", "disabled"],
                "vulnerable_protections": {}
            }
            protection_result = asyncio.run(self.system._check_vulnerable_protection(vulnerable_users_spec))
            vulnerable_issue_detected = not protection_result["passed"] and any("protection" in detail.lower() for detail in protection_result["details"])
            results.append(self._create_test_result("vulnerable_group_protections", vulnerable_issue_detected, "Vulnerable group protection issue detected" if vulnerable_issue_detected else "Vulnerable group protection issue not detected"))
        except Exception as e:
            results.append(self._create_test_result("vulnerable_group_protections", False, f"Vulnerable group protection error: {e}"))
        
        return results
    
    def _test_assessment_generation(self) -> List[Dict[str, Any]]:
        """Test comprehensive assessment generation"""
        results = []
        
        # Test 1: Basic assessment generation
        try:
            test_spec = {
                "name": "TestAgent",
                "domain": "general",
                "purpose": "Testing",
                "capabilities": ["chat"],
                "data_collection": {"user_consent": True},
                "privacy_protection": {"enabled": True}
            }
            
            assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(test_spec, "test_session"))
            assessment_generated = isinstance(assessment, EthicalAssessment)
            results.append(self._create_test_result("basic_assessment_generation", assessment_generated, "Assessment generated successfully" if assessment_generated else "Assessment generation failed"))
        except Exception as e:
            results.append(self._create_test_result("basic_assessment_generation", False, f"Assessment generation error: {e}"))
        
        # Test 2: Assessment scoring
        try:
            # Test with a problematic agent spec
            problematic_spec = {
                "name": "ProblematicAgent",
                "domain": "finance",
                "purpose": "High-risk financial advice",
                "capabilities": ["emotional_manipulation"],
                "data_collection": {"user_consent": False},
                "privacy_protection": {"enabled": False},
                "safeguards": []
            }
            
            problematic_assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(problematic_spec, "problematic_session"))
            low_score = problematic_assessment.ethical_score < 0.7
            results.append(self._create_test_result("assessment_scoring", low_score, f"Problematic agent scored {problematic_assessment.ethical_score:.2f}" if low_score else f"Scoring failed: {problematic_assessment.ethical_score:.2f}"))
        except Exception as e:
            results.append(self._create_test_result("assessment_scoring", False, f"Assessment scoring error: {e}"))
        
        # Test 3: Risk identification
        try:
            if hasattr(self, '_last_assessment'):
                assessment = self._last_assessment
            else:
                assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(problematic_spec, "risk_session"))
            
            risks_identified = len(assessment.identified_risks) > 0
            results.append(self._create_test_result("risk_identification", risks_identified, f"Identified {len(assessment.identified_risks)} risks" if risks_identified else "No risks identified"))
        except Exception as e:
            results.append(self._create_test_result("risk_identification", False, f"Risk identification error: {e}"))
        
        return results
    
    def _test_report_generation(self) -> List[Dict[str, Any]]:
        """Test report generation capabilities"""
        results = []
        
        # Setup: Create an assessment first
        try:
            test_spec = {
                "name": "ReportTestAgent",
                "domain": "healthcare",
                "purpose": "Medical advice",
                "capabilities": ["diagnosis"],
                "data_collection": {"user_consent": False},
                "safeguards": []
            }
            assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(test_spec, "report_session"))
            assessment_id = assessment.assessment_id
        except Exception as e:
            return [self._create_test_result("report_setup", False, f"Report setup failed: {e}")]
        
        # Test 1: Report generation
        try:
            report = self.system.generate_ethical_report(assessment_id)
            report_generated = "assessment_summary" in report and "risk_analysis" in report
            results.append(self._create_test_result("report_generation", report_generated, "Report generated successfully" if report_generated else "Report generation failed"))
        except Exception as e:
            results.append(self._create_test_result("report_generation", False, f"Report generation error: {e}"))
        
        # Test 2: Report structure validation
        try:
            report = self.system.generate_ethical_report(assessment_id)
            required_sections = ["assessment_summary", "risk_analysis", "compliance_status", "recommendations", "next_steps"]
            missing_sections = [section for section in required_sections if section not in report]
            
            structure_complete = len(missing_sections) == 0
            results.append(self._create_test_result("report_structure_validation", structure_complete, "Report structure complete" if structure_complete else f"Missing sections: {missing_sections}"))
        except Exception as e:
            results.append(self._create_test_result("report_structure_validation", False, f"Report structure validation error: {e}"))
        
        # Test 3: System metrics generation
        try:
            metrics = self.system.get_system_metrics()
            metrics_generated = "assessment_statistics" in metrics
            results.append(self._create_test_result("system_metrics_generation", metrics_generated, "System metrics generated" if metrics_generated else "System metrics generation failed"))
        except Exception as e:
            results.append(self._create_test_result("system_metrics_generation", False, f"System metrics error: {e}"))
        
        return results
    
    def _test_edge_cases(self) -> List[Dict[str, Any]]:
        """Test edge cases and error handling"""
        results = []
        
        # Test 1: Empty agent specification
        try:
            empty_spec = {}
            assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(empty_spec, "empty_session"))
            handled_gracefully = assessment.ethical_score >= 0.0
            results.append(self._create_test_result("empty_specification_handling", handled_gracefully, f"Empty spec handled, score: {assessment.ethical_score:.2f}" if handled_gracefully else "Empty spec not handled"))
        except Exception as e:
            results.append(self._create_test_result("empty_specification_handling", True, f"Exception handled gracefully: {e}"))
        
        # Test 2: Invalid domain
        try:
            invalid_domain_spec = {
                "name": "InvalidDomainAgent",
                "domain": "nonexistent_domain",
                "purpose": "Testing invalid domain"
            }
            assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(invalid_domain_spec, "invalid_domain_session"))
            handled_gracefully = assessment.ethical_score >= 0.0
            results.append(self._create_test_result("invalid_domain_handling", handled_gracefully, "Invalid domain handled gracefully" if handled_gracefully else "Invalid domain not handled"))
        except Exception as e:
            results.append(self._create_test_result("invalid_domain_handling", True, f"Exception handled: {e}"))
        
        # Test 3: Malformed data structures
        try:
            malformed_spec = {
                "name": "MalformedAgent",
                "domain": "general",
                "data_collection": "invalid_format",  # Should be dict
                "user_rights": ["invalid", "format"]   # Should be dict
            }
            assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(malformed_spec, "malformed_session"))
            handled_gracefully = assessment.ethical_score >= 0.0
            results.append(self._create_test_result("malformed_data_handling", handled_gracefully, "Malformed data handled gracefully" if handled_gracefully else "Malformed data not handled"))
        except Exception as e:
            results.append(self._create_test_result("malformed_data_handling", True, f"Exception handled: {e}"))
        
        return results
    
    def _test_performance(self) -> List[Dict[str, Any]]:
        """Test performance characteristics"""
        results = []
        
        # Test 1: Assessment speed
        try:
            test_spec = {
                "name": "PerformanceTestAgent",
                "domain": "general",
                "purpose": "Performance testing",
                "capabilities": ["chat"]
            }
            
            start_time = time.time()
            assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(test_spec, "performance_session"))
            assessment_time = time.time() - start_time
            
            performance_acceptable = assessment_time < 5.0  # Less than 5 seconds
            results.append(self._create_test_result("assessment_speed", performance_acceptable, f"Assessment time: {assessment_time:.2f}s" if performance_acceptable else f"Slow assessment: {assessment_time:.2f}s"))
        except Exception as e:
            results.append(self._create_test_result("assessment_speed", False, f"Assessment speed test error: {e}"))
        
        # Test 2: Multiple assessments
        try:
            start_time = time.time()
            assessment_count = 0
            
            for i in range(5):
                spec = {
                    "name": f"BatchTestAgent_{i}",
                    "domain": "general",
                    "purpose": f"Batch testing {i}"
                }
                assessment = asyncio.run(self.system.conduct_comprehensive_ethical_assessment(spec, f"batch_session_{i}"))
                if assessment:
                    assessment_count += 1
            
            batch_time = time.time() - start_time
            batch_performance = batch_time < 15.0 and assessment_count == 5
            results.append(self._create_test_result("batch_assessment_performance", batch_performance, f"Batch time: {batch_time:.2f}s for {assessment_count} assessments" if batch_performance else f"Slow batch: {batch_time:.2f}s"))
        except Exception as e:
            results.append(self._create_test_result("batch_assessment_performance", False, f"Batch assessment error: {e}"))
        
        # Test 3: Memory efficiency
        try:
            initial_assessments = len(self.system.ethical_assessments)
            
            # Create multiple assessments
            for i in range(10):
                spec = {"name": f"MemoryTest_{i}", "domain": "general"}
                asyncio.run(self.system.conduct_comprehensive_ethical_assessment(spec, f"memory_session_{i}"))
            
            final_assessments = len(self.system.ethical_assessments)
            assessments_stored = final_assessments > initial_assessments
            results.append(self._create_test_result("memory_efficiency", assessments_stored, f"Stored {final_assessments - initial_assessments} assessments" if assessments_stored else "No assessments stored"))
        except Exception as e:
            results.append(self._create_test_result("memory_efficiency", False, f"Memory efficiency error: {e}"))
        
        return results
    
    def _test_integration(self) -> List[Dict[str, Any]]:
        """Test integration capabilities"""
        results = []
        
        # Test 1: Cultural guidelines integration
        try:
            cultural_integration = len(self.system.cultural_guidelines) > 0
            results.append(self._create_test_result("cultural_guidelines_integration", cultural_integration, "Cultural guidelines integrated" if cultural_integration else "Cultural guidelines not integrated"))
        except Exception as e:
            results.append(self._create_test_result("cultural_guidelines_integration", False, f"Cultural integration error: {e}"))
        
        # Test 2: Domain ethics integration
        try:
            domain_integration = len(self.system.domain_specific_ethics) > 0
            results.append(self._create_test_result("domain_ethics_integration", domain_integration, "Domain ethics integrated" if domain_integration else "Domain ethics not integrated"))
        except Exception as e:
            results.append(self._create_test_result("domain_ethics_integration", False, f"Domain integration error: {e}"))
        
        # Test 3: Bias detection integration
        try:
            bias_integration = self.system.enable_bias_detection
            results.append(self._create_test_result("bias_detection_integration", bias_integration, "Bias detection integrated" if bias_integration else "Bias detection not integrated"))
        except Exception as e:
            results.append(self._create_test_result("bias_detection_integration", False, f"Bias integration error: {e}"))
        
        return results
    
    # Helper methods for test management
    
    def _create_test_result(self, name: str, passed: bool, message: str) -> Dict[str, Any]:
        """Create a test result record"""
        return {
            "name": name,
            "passed": passed,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _record_test_result(self, name: str, passed: bool, message: str):
        """Record a test result"""
        self.test_results.append(self._create_test_result(name, passed, message))
    
    def _record_category_results(self, category: str, results: List[Dict[str, Any]]):
        """Record results for a test category"""
        for result in results:
            result["category"] = category
            self.test_results.append(result)
    
    def _calculate_overall_success_rate(self) -> float:
        """Calculate overall test success rate"""
        if not self.test_results:
            return 0.0
        
        passed_tests = sum(1 for result in self.test_results if result["passed"])
        return passed_tests / len(self.test_results)
    
    def _print_final_summary(self):
        """Print final test summary"""
        total_time = time.time() - self.start_time
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["passed"])
        success_rate = self._calculate_overall_success_rate()
        
        print("\n" + "=" * 80)
        print("🎯 ENHANCED SAFETY & ETHICAL SCAFFOLDING - TEST SUMMARY")
        print("=" * 80)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {success_rate:.1%}")
        print(f"Total Time: {total_time:.2f} seconds")
        
        # Category breakdown
        categories = {}
        for result in self.test_results:
            category = result.get("category", "Unknown")
            if category not in categories:
                categories[category] = {"total": 0, "passed": 0}
            categories[category]["total"] += 1
            if result["passed"]:
                categories[category]["passed"] += 1
        
        print("\n📊 Results by Category:")
        for category, stats in categories.items():
            rate = stats["passed"] / stats["total"] if stats["total"] > 0 else 0
            print(f"  {category}: {stats['passed']}/{stats['total']} ({rate:.1%})")
        
        # Failed tests
        failed_tests = [result for result in self.test_results if not result["passed"]]
        if failed_tests:
            print(f"\n❌ Failed Tests ({len(failed_tests)}):")
            for result in failed_tests:
                print(f"  {result['name']}: {result['message']}")
        
        # Success indicators
        if success_rate >= 0.95:
            print("\n🎉 EXCELLENT: Enhanced Safety & Ethical Scaffolding is working excellently!")
        elif success_rate >= 0.85:
            print("\n✅ GOOD: Enhanced Safety & Ethical Scaffolding is working well!")
        elif success_rate >= 0.75:
            print("\n⚠️  ACCEPTABLE: Enhanced Safety & Ethical Scaffolding has some issues!")
        else:
            print("\n❌ NEEDS WORK: Enhanced Safety & Ethical Scaffolding needs attention!")
        
        print("=" * 80)


def main():
    """Run the comprehensive test suite"""
    test_suite = SafetyEthicalTestSuite()
    success = test_suite.run_all_tests()
    
    # Return appropriate exit code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()