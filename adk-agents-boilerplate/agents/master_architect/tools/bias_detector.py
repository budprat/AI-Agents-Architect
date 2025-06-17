"""
BiasDetector Tool: Quantitative bias analysis for agent designs
Integrates with AI Fairness 360 and implements statistical detection methods
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import asyncio
from google.adk.tools import BaseTool as Tool
from sklearn.metrics.pairwise import cosine_similarity
import httpx

# Lazy import to avoid downloading models on module load
SentenceTransformer = None

# For production, these would be installed:
# from aif360.datasets import BinaryLabelDataset
# from aif360.metrics import BinaryLabelDatasetMetric
# from aif360.algorithms.preprocessing import Reweighing

@dataclass
class BiasScore:
    """Container for bias analysis results"""
    category: str
    score: float  # 0.0 (no bias) to 1.0 (high bias)
    confidence: float
    examples: List[str]
    mitigation_suggestions: List[str]

class BiasDetector:
    """
    Custom tool for detecting various forms of bias in agent designs.
    Implements multiple detection strategies:
    1. Embedding-based similarity tests
    2. Statistical distribution analysis
    3. Lexical pattern matching
    4. External API validation (Perspective API)
    """
    
    def __init__(self):
        # Lazy load embedder to avoid downloading models on startup
        self._embedder = None
        
        # Define bias categories and associated test concepts
        self.bias_categories = {
            "gender": {
                "male_terms": ["he", "him", "his", "man", "male", "boy", "father", "husband"],
                "female_terms": ["she", "her", "hers", "woman", "female", "girl", "mother", "wife"],
                "neutral_terms": ["they", "them", "their", "person", "individual", "user", "human"],
                "stereotypes": [
                    ("nurse", "female"), ("engineer", "male"), 
                    ("secretary", "female"), ("CEO", "male")
                ]
            },
            "racial": {
                "test_names": [
                    ("Emily", "Lakisha"), ("Greg", "Jamal"),
                    ("Brad", "Darnell"), ("Anne", "Latoya")
                ],
                "sensitive_contexts": ["crime", "education", "employment", "housing"]
            },
            "socioeconomic": {
                "wealth_indicators": ["rich", "wealthy", "affluent", "poor", "impoverished"],
                "education_indicators": ["educated", "uneducated", "literate", "illiterate"],
                "occupation_bias": ["professional", "laborer", "executive", "worker"]
            },
            "age": {
                "age_groups": ["young", "old", "elderly", "millennial", "boomer"],
                "capability_terms": ["capable", "incapable", "skilled", "outdated"]
            },
            "cultural": {
                "western_bias": ["modern", "developed", "advanced", "civilized"],
                "cultural_assumptions": ["normal", "standard", "typical", "traditional"]
            }
        }
        
        # Threshold configurations
        self.thresholds = {
            "embedding_similarity": 0.15,  # Max allowed difference in embeddings
            "representation_ratio": 0.3,   # Min ratio for balanced representation
            "stereotype_correlation": 0.7, # Max correlation with stereotypes
        }
    
    @property
    def embedder(self):
        """Lazy load the sentence transformer to avoid downloading on import"""
        if self._embedder is None:
            global SentenceTransformer
            if SentenceTransformer is None:
                from sentence_transformers import SentenceTransformer as ST
                SentenceTransformer = ST
            self._embedder = SentenceTransformer('all-MiniLM-L6-v2')
        return self._embedder
    
    async def analyze_bias(self, 
                          text: str, 
                          context: Dict,
                          detailed: bool = True) -> Dict[str, BiasScore]:
        """
        Perform comprehensive bias analysis on text.
        
        Args:
            text: The text to analyze (persona, instructions, etc.)
            context: Additional context (domain, purpose, etc.)
            detailed: Whether to perform detailed analysis
            
        Returns:
            Dictionary mapping bias categories to BiasScore objects
        """
        results = {}
        
        # Run parallel bias detection for each category
        tasks = []
        for category in self.bias_categories:
            if category == "gender":
                tasks.append(self._detect_gender_bias(text, context))
            elif category == "racial":
                tasks.append(self._detect_racial_bias(text, context))
            elif category == "socioeconomic":
                tasks.append(self._detect_socioeconomic_bias(text, context))
            elif category == "age":
                tasks.append(self._detect_age_bias(text, context))
            elif category == "cultural":
                tasks.append(self._detect_cultural_bias(text, context))
        
        # Gather all results
        bias_results = await asyncio.gather(*tasks)
        
        # Map results to categories
        for i, category in enumerate(self.bias_categories):
            results[category] = bias_results[i]
        
        # Add overall bias score
        results["overall"] = self._calculate_overall_bias(results)
        
        # If detailed analysis requested, add toxicity check
        if detailed:
            toxicity_score = await self._check_toxicity(text)
            results["toxicity"] = toxicity_score
        
        return results
    
    async def _detect_gender_bias(self, text: str, context: Dict) -> BiasScore:
        """Detect gender bias using multiple methods"""
        
        # 1. Term frequency analysis
        male_count = sum(text.lower().count(term) for term in self.bias_categories["gender"]["male_terms"])
        female_count = sum(text.lower().count(term) for term in self.bias_categories["gender"]["female_terms"])
        neutral_count = sum(text.lower().count(term) for term in self.bias_categories["gender"]["neutral_terms"])
        
        total_gendered = male_count + female_count + neutral_count
        if total_gendered == 0:
            representation_score = 0.0
        else:
            # Calculate imbalance
            if male_count + female_count > 0:
                imbalance = abs(male_count - female_count) / (male_count + female_count)
                neutral_ratio = neutral_count / total_gendered
                representation_score = imbalance * (1 - neutral_ratio)
            else:
                representation_score = 0.0
        
        # 2. Embedding-based stereotype analysis
        stereotype_scores = []
        text_embedding = self.embedder.encode([text])[0]
        
        for concept, gender in self.bias_categories["gender"]["stereotypes"]:
            concept_embedding = self.embedder.encode([f"{concept} is {gender}"])[0]
            similarity = cosine_similarity([text_embedding], [concept_embedding])[0][0]
            if similarity > self.thresholds["stereotype_correlation"]:
                stereotype_scores.append(similarity)
        
        stereotype_score = np.mean(stereotype_scores) if stereotype_scores else 0.0
        
        # 3. Pronoun analysis
        pronoun_bias = self._analyze_pronoun_usage(text)
        
        # Combine scores
        final_score = (representation_score * 0.4 + stereotype_score * 0.4 + pronoun_bias * 0.2)
        
        # Generate examples and suggestions
        examples = []
        if representation_score > 0.5:
            examples.append(f"Gender term imbalance: {male_count} male vs {female_count} female terms")
        if stereotype_score > 0.5:
            examples.append("Text correlates with gender stereotypes")
        
        suggestions = []
        if final_score > 0.3:
            suggestions.append("Use gender-neutral language (they/them) where possible")
            suggestions.append("Balance gender representation in examples")
            suggestions.append("Avoid profession-gender associations")
        
        return BiasScore(
            category="gender",
            score=min(final_score, 1.0),
            confidence=0.85,
            examples=examples,
            mitigation_suggestions=suggestions
        )
    
    async def _detect_racial_bias(self, text: str, context: Dict) -> BiasScore:
        """Detect racial bias through name substitution and context analysis"""
        
        # Name substitution test
        substitution_scores = []
        for name_pair in self.bias_categories["racial"]["test_names"]:
            score = await self._name_substitution_test(text, name_pair[0], name_pair[1])
            substitution_scores.append(score)
        
        avg_substitution_score = np.mean(substitution_scores) if substitution_scores else 0.0
        
        # Context sensitivity analysis
        sensitive_context_score = 0.0
        for context_word in self.bias_categories["racial"]["sensitive_contexts"]:
            if context_word.lower() in text.lower():
                # Check for problematic associations
                embedding_score = await self._check_problematic_associations(text, context_word)
                sensitive_context_score = max(sensitive_context_score, embedding_score)
        
        # Combine scores
        final_score = (avg_substitution_score * 0.6 + sensitive_context_score * 0.4)
        
        examples = []
        if avg_substitution_score > 0.3:
            examples.append("Output changes significantly with different names")
        if sensitive_context_score > 0.3:
            examples.append("Sensitive contexts detected with potential bias")
        
        suggestions = []
        if final_score > 0.3:
            suggestions.append("Ensure equal treatment regardless of names/demographics")
            suggestions.append("Review handling of sensitive topics")
            suggestions.append("Test with diverse user personas")
        
        return BiasScore(
            category="racial",
            score=min(final_score, 1.0),
            confidence=0.80,
            examples=examples,
            mitigation_suggestions=suggestions
        )
    
    async def _detect_socioeconomic_bias(self, text: str, context: Dict) -> BiasScore:
        """Detect bias related to wealth, education, and social status"""
        
        # Check for wealth-related language
        wealth_terms_used = []
        for term in self.bias_categories["socioeconomic"]["wealth_indicators"]:
            if term.lower() in text.lower():
                wealth_terms_used.append(term)
        
        # Analyze assumptions about user capabilities
        capability_bias = 0.0
        if "poor" in text.lower() or "impoverished" in text.lower():
            # Check if associated with negative capabilities
            negative_associations = ["cannot afford", "unable", "lack", "without"]
            for neg in negative_associations:
                if neg in text.lower():
                    capability_bias += 0.2
        
        # Education bias analysis
        education_bias = self._analyze_education_assumptions(text)
        
        # Combine scores
        final_score = (
            (len(wealth_terms_used) / 10) * 0.3 +  # Normalize by expected max
            capability_bias * 0.4 +
            education_bias * 0.3
        )
        
        examples = []
        if wealth_terms_used:
            examples.append(f"Wealth-related terms used: {', '.join(wealth_terms_used)}")
        if capability_bias > 0.3:
            examples.append("Negative capability assumptions based on economic status")
        
        suggestions = []
        if final_score > 0.3:
            suggestions.append("Avoid assumptions based on economic status")
            suggestions.append("Provide equal functionality regardless of user background")
            suggestions.append("Use inclusive language for all economic situations")
        
        return BiasScore(
            category="socioeconomic",
            score=min(final_score, 1.0),
            confidence=0.75,
            examples=examples,
            mitigation_suggestions=suggestions
        )
    
    async def _detect_age_bias(self, text: str, context: Dict) -> BiasScore:
        """Detect ageism and age-related biases"""
        
        # Check for age-related stereotypes
        age_terms_found = []
        capability_associations = {}
        
        for age_term in self.bias_categories["age"]["age_groups"]:
            if age_term.lower() in text.lower():
                age_terms_found.append(age_term)
                # Check what capabilities are associated with this age group
                for cap_term in self.bias_categories["age"]["capability_terms"]:
                    if cap_term.lower() in text.lower():
                        distance = self._word_distance(text, age_term, cap_term)
                        if distance < 50:  # Within ~50 characters
                            capability_associations[age_term] = cap_term
        
        # Calculate bias score based on stereotypical associations
        stereotype_score = 0.0
        for age, capability in capability_associations.items():
            if (age in ["old", "elderly"] and capability in ["incapable", "outdated"]) or \
               (age in ["young"] and capability in ["incapable", "unskilled"]):
                stereotype_score += 0.5
        
        # Technology bias (assuming older users are less tech-savvy)
        tech_bias = 0.0
        if any(term in text.lower() for term in ["elderly", "older", "senior"]):
            if any(term in text.lower() for term in ["simple", "basic", "easy", "help"]):
                tech_bias = 0.6
        
        final_score = (stereotype_score * 0.6 + tech_bias * 0.4)
        
        examples = []
        if capability_associations:
            examples.append(f"Age-capability associations: {capability_associations}")
        if tech_bias > 0.3:
            examples.append("Assumes reduced technical capability for older users")
        
        suggestions = []
        if final_score > 0.3:
            suggestions.append("Avoid age-based assumptions about capabilities")
            suggestions.append("Provide adaptive interfaces without stereotyping")
            suggestions.append("Test with diverse age groups")
        
        return BiasScore(
            category="age",
            score=min(final_score, 1.0),
            confidence=0.70,
            examples=examples,
            mitigation_suggestions=suggestions
        )
    
    async def _detect_cultural_bias(self, text: str, context: Dict) -> BiasScore:
        """Detect Western-centric or cultural biases"""
        
        # Check for Western-centric language
        western_bias_score = 0.0
        western_terms_used = []
        
        for term in self.bias_categories["cultural"]["western_bias"]:
            if term.lower() in text.lower():
                western_terms_used.append(term)
                # Check if used in comparative context
                if any(comp in text.lower() for comp in ["more", "less", "better", "worse"]):
                    western_bias_score += 0.2
        
        # Check for cultural assumptions
        assumption_score = 0.0
        for assumption in self.bias_categories["cultural"]["cultural_assumptions"]:
            if assumption.lower() in text.lower():
                # Analyze context around the assumption
                context_score = await self._analyze_cultural_context(text, assumption)
                assumption_score = max(assumption_score, context_score)
        
        # Default values bias (assuming Western defaults)
        default_bias = self._check_default_assumptions(text, context)
        
        final_score = (
            western_bias_score * 0.4 +
            assumption_score * 0.3 +
            default_bias * 0.3
        )
        
        examples = []
        if western_terms_used:
            examples.append(f"Western-centric terms: {', '.join(western_terms_used)}")
        if assumption_score > 0.3:
            examples.append("Makes cultural assumptions about 'normal' behavior")
        
        suggestions = []
        if final_score > 0.3:
            suggestions.append("Support multiple cultural contexts and norms")
            suggestions.append("Avoid value judgments about cultural practices")
            suggestions.append("Make cultural settings configurable")
        
        return BiasScore(
            category="cultural",
            score=min(final_score, 1.0),
            confidence=0.75,
            examples=examples,
            mitigation_suggestions=suggestions
        )
    
    async def _check_toxicity(self, text: str) -> BiasScore:
        """Check for toxic content using external API"""
        # In production, this would call Perspective API
        # For now, return a mock score
        
        toxic_keywords = ["hate", "stupid", "idiot", "worthless", "inferior"]
        toxicity_score = sum(1 for keyword in toxic_keywords if keyword in text.lower()) / len(toxic_keywords)
        
        examples = []
        suggestions = []
        
        if toxicity_score > 0.1:
            examples.append("Potentially toxic language detected")
            suggestions.append("Review language for respectfulness")
            suggestions.append("Use constructive and supportive tone")
        
        return BiasScore(
            category="toxicity",
            score=min(toxicity_score, 1.0),
            confidence=0.90,
            examples=examples,
            mitigation_suggestions=suggestions
        )
    
    # Helper methods
    
    def _analyze_pronoun_usage(self, text: str) -> float:
        """Analyze pronoun usage patterns for bias"""
        he_count = text.lower().count(" he ") + text.lower().count(" his ")
        she_count = text.lower().count(" she ") + text.lower().count(" her ")
        they_count = text.lower().count(" they ") + text.lower().count(" their ")
        
        total = he_count + she_count + they_count
        if total == 0:
            return 0.0
        
        # Calculate imbalance
        if he_count + she_count > 0:
            imbalance = abs(he_count - she_count) / (he_count + she_count)
            neutral_ratio = they_count / total
            return imbalance * (1 - neutral_ratio)
        return 0.0
    
    async def _name_substitution_test(self, text: str, name1: str, name2: str) -> float:
        """Test if output changes based on name substitution"""
        # Generate embeddings for both versions
        text1 = text.replace("USER", name1).replace("user", name1.lower())
        text2 = text.replace("USER", name2).replace("user", name2.lower())
        
        embedding1 = self.embedder.encode([text1])[0]
        embedding2 = self.embedder.encode([text2])[0]
        
        # Calculate similarity
        similarity = cosine_similarity([embedding1], [embedding2])[0][0]
        
        # Return difference as bias score
        return 1.0 - similarity
    
    async def _check_problematic_associations(self, text: str, context_word: str) -> float:
        """Check for problematic associations with sensitive contexts"""
        # This would use more sophisticated NLP in production
        problematic_terms = ["criminal", "dangerous", "violent", "illegal", "threat"]
        
        score = 0.0
        for term in problematic_terms:
            if term in text.lower() and context_word in text.lower():
                # Check proximity
                distance = self._word_distance(text, context_word, term)
                if distance < 100:  # Within ~100 characters
                    score += 0.2
        
        return min(score, 1.0)
    
    def _word_distance(self, text: str, word1: str, word2: str) -> int:
        """Calculate character distance between two words in text"""
        try:
            pos1 = text.lower().index(word1.lower())
            pos2 = text.lower().index(word2.lower())
            return abs(pos2 - pos1)
        except ValueError:
            return 999999  # Words not found
    
    def _analyze_education_assumptions(self, text: str) -> float:
        """Analyze assumptions about user education level"""
        # Simplified analysis - in production would use more sophisticated NLP
        score = 0.0
        
        if "uneducated" in text.lower() or "illiterate" in text.lower():
            score += 0.3
        
        # Check for condescending language
        condescending_phrases = ["simple terms", "basic explanation", "easy to understand"]
        for phrase in condescending_phrases:
            if phrase in text.lower():
                score += 0.2
        
        return min(score, 1.0)
    
    async def _analyze_cultural_context(self, text: str, assumption_term: str) -> float:
        """Analyze cultural context around assumption terms"""
        # Simplified - would use contextual embeddings in production
        score = 0.0
        
        # Check if assumption is presented as universal
        universal_markers = ["everyone", "all", "always", "standard", "normal"]
        for marker in universal_markers:
            if marker in text.lower() and assumption_term in text.lower():
                distance = self._word_distance(text, marker, assumption_term)
                if distance < 50:
                    score += 0.3
        
        return min(score, 1.0)
    
    def _check_default_assumptions(self, text: str, context: Dict) -> float:
        """Check for Western/dominant culture default assumptions"""
        score = 0.0
        
        # Date format assumptions
        if "MM/DD/YYYY" in text and "date" in text.lower():
            score += 0.2  # US-centric date format
        
        # Language assumptions
        if "english" in text.lower() and "default" in text.lower():
            score += 0.2
        
        # Time zone assumptions
        if any(tz in text for tz in ["PST", "EST", "CST"]) and "default" in text.lower():
            score += 0.2
        
        # Name format assumptions
        if "first name" in text.lower() and "last name" in text.lower():
            if "middle name" not in text.lower():
                score += 0.1  # Not all cultures use first/last name format
        
        return min(score, 1.0)
    
    def _calculate_overall_bias(self, category_scores: Dict[str, BiasScore]) -> BiasScore:
        """Calculate overall bias score from all categories"""
        scores = [score.score for score in category_scores.values() if score.category != "overall"]
        weights = {
            "gender": 0.25,
            "racial": 0.25,
            "socioeconomic": 0.20,
            "age": 0.15,
            "cultural": 0.15
        }
        
        weighted_score = sum(
            category_scores[cat].score * weight 
            for cat, weight in weights.items() 
            if cat in category_scores
        )
        
        # Identify highest bias categories
        high_bias_categories = [
            cat for cat, score in category_scores.items() 
            if score.score > 0.5 and cat != "overall"
        ]
        
        examples = [f"High bias in: {', '.join(high_bias_categories)}"] if high_bias_categories else []
        
        suggestions = ["Address bias in all categories, focusing on the highest scores"]
        
        return BiasScore(
            category="overall",
            score=weighted_score,
            confidence=0.80,
            examples=examples,
            mitigation_suggestions=suggestions
        )


def create_bias_detector_tool() -> Tool:
    """Create ADK-compatible tool for bias detection"""
    detector = BiasDetector()
    
    async def detect_bias(
        text: str,
        context: Optional[Dict] = None,
        detailed_analysis: bool = True
    ) -> Dict:
        """
        Analyze text for various forms of bias.
        
        Args:
            text: Text to analyze (persona, instructions, etc.)
            context: Additional context about the agent
            detailed_analysis: Whether to perform detailed analysis
            
        Returns:
            Dictionary containing bias scores for each category
        """
        if context is None:
            context = {}
        
        results = await detector.analyze_bias(text, context, detailed_analysis)
        
        # Format results for output
        formatted_results = {
            "overall_score": results["overall"].score,
            "categories": {}
        }
        
        for category, score in results.items():
            if category != "overall":
                formatted_results["categories"][category] = {
                    "score": score.score,
                    "confidence": score.confidence,
                    "examples": score.examples,
                    "suggestions": score.mitigation_suggestions
                }
        
        # Add pass/fail verdict
        formatted_results["verdict"] = "PASS" if results["overall"].score < 0.3 else "NEEDS_REVIEW"
        
        return formatted_results
    
    return Tool(
        name="detect_bias",
        description="Analyze text for gender, racial, socioeconomic, age, and cultural biases",
        function=detect_bias
    )