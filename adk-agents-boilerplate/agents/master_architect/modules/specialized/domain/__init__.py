"""Domain-specific expert modules for specialized agent capabilities."""

from .medical_triage_module import MedicalTriageModule
from .legal_analyzer_module import LegalAnalyzerModule
from .financial_risk_module import FinancialRiskModule
from .creative_continuity_module import CreativeContinuityModule

__all__ = [
    "MedicalTriageModule",
    "LegalAnalyzerModule", 
    "FinancialRiskModule",
    "CreativeContinuityModule"
]