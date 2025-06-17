"""Creative Continuity Module for creative domain agents."""

import logging
from typing import Dict, Any, List, Optional, Tuple, Set
import json
import hashlib
from datetime import datetime
from collections import defaultdict
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class CreativeContinuityModule(BaseModule):
    """Worldbuilding and story continuity tracking for creative agents."""
    
    def __init__(self):
        super().__init__()
        self.name = "creative_continuity"
        self.description = "Worldbuilding continuity, narrative consistency, and creative element tracking"
        self.dependencies = ["networkx>=3.0", "fuzzywuzzy>=0.18.0"]
        self.imports = ["logging", "json", "hashlib", "collections", "datetime", "typing"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate creative continuity code."""
        enable_worldbuilding = config.get('enable_worldbuilding', True)
        enable_character_tracking = config.get('enable_character_tracking', True)
        enable_plot_consistency = config.get('enable_plot_consistency', True)
        enable_timeline_management = config.get('enable_timeline_management', True)
        creative_domains = config.get('creative_domains', ['fiction', 'screenplay', 'game', 'comic'])
        
        return f'''
    # Creative Continuity Module
    
    def _initialize_creative_continuity(self):
        """Initialize creative continuity components."""
        self.enable_worldbuilding = {enable_worldbuilding}
        self.enable_character_tracking = {enable_character_tracking}
        self.enable_plot_consistency = {enable_plot_consistency}
        self.enable_timeline_management = {enable_timeline_management}
        self.creative_domains = {creative_domains}
        
        # Initialize continuity databases
        self.world_elements = self._initialize_world_database()
        self.character_registry = self._initialize_character_registry()
        self.plot_threads = self._initialize_plot_tracker()
        self.timeline = self._initialize_timeline()
        self.continuity_rules = self._load_continuity_rules()
        
        # Relationship graphs
        self.character_relationships = defaultdict(dict)
        self.location_connections = defaultdict(set)
        self.object_ownership = defaultdict(set)
        
        logger.info(f"Creative continuity initialized for domains: {{self.creative_domains}}")
    
    def _initialize_world_database(self) -> Dict[str, Dict[str, Any]]:
        """Initialize worldbuilding element database."""
        return {{
            "locations": {{}},
            "cultures": {{}},
            "languages": {{}},
            "magic_systems": {{}},
            "technology": {{}},
            "history": {{}},
            "mythology": {{}},
            "geography": {{}},
            "politics": {{}},
            "economics": {{}}
        }}
    
    def _initialize_character_registry(self) -> Dict[str, Dict[str, Any]]:
        """Initialize character tracking registry."""
        return {{
            "main_characters": {{}},
            "supporting_characters": {{}},
            "background_characters": {{}},
            "character_arcs": {{}},
            "character_states": {{}}  # Track character states over time
        }}
    
    def _initialize_plot_tracker(self) -> Dict[str, Any]:
        """Initialize plot and narrative tracking."""
        return {{
            "main_plot": {{}},
            "subplots": {{}},
            "plot_points": [],
            "conflicts": {{}},
            "resolutions": {{}},
            "foreshadowing": [],
            "callbacks": [],
            "themes": set()
        }}
    
    def _initialize_timeline(self) -> Dict[str, Any]:
        """Initialize timeline management system."""
        return {{
            "events": [],
            "chronological_order": [],
            "narrative_order": [],
            "flashbacks": [],
            "flashforwards": [],
            "parallel_timelines": {{}},
            "time_rules": {{}}  # Rules for time travel, if applicable
        }}
    
    def _load_continuity_rules(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load continuity rules for different creative domains."""
        return {{
            "character_consistency": [
                {{
                    "rule": "personality_traits",
                    "description": "Character traits must remain consistent unless justified by development",
                    "severity": "high"
                }},
                {{
                    "rule": "physical_attributes",
                    "description": "Physical characteristics cannot change without explanation",
                    "severity": "high"
                }},
                {{
                    "rule": "knowledge_limitations",
                    "description": "Characters cannot know information they haven't learned",
                    "severity": "critical"
                }}
            ],
            "world_consistency": [
                {{
                    "rule": "physics_laws",
                    "description": "Established physical laws must be consistently applied",
                    "severity": "high"
                }},
                {{
                    "rule": "magic_rules",
                    "description": "Magic/technology systems must follow established rules",
                    "severity": "high"
                }},
                {{
                    "rule": "geography_permanence",
                    "description": "Geographical features must remain consistent",
                    "severity": "medium"
                }}
            ],
            "temporal_consistency": [
                {{
                    "rule": "causality",
                    "description": "Cause must precede effect in timeline",
                    "severity": "critical"
                }},
                {{
                    "rule": "age_progression",
                    "description": "Character ages must progress correctly with time",
                    "severity": "high"
                }},
                {{
                    "rule": "historical_accuracy",
                    "description": "Historical events must align with established timeline",
                    "severity": "medium"
                }}
            ]
        }}
    
    async def register_world_element(self, element_type: str, element_data: Dict[str, Any]) -> Dict[str, Any]:
        """Register a new worldbuilding element.
        
        Args:
            element_type: Type of element (location, culture, etc.)
            element_data: Element details
            
        Returns:
            Dict containing registration result
        """
        if not self.enable_worldbuilding:
            return {{"error": "Worldbuilding is disabled"}}
        
        if element_type not in self.world_elements:
            return {{"error": f"Unknown element type: {{element_type}}"}}
        
        # Generate unique ID
        element_id = self._generate_element_id(element_type, element_data)
        
        # Check for conflicts
        conflicts = await self._check_world_conflicts(element_type, element_data)
        if conflicts:
            return {{
                "success": False,
                "element_id": element_id,
                "conflicts": conflicts,
                "suggestion": "Resolve conflicts before registering"
            }}
        
        # Register element
        self.world_elements[element_type][element_id] = {{
            "id": element_id,
            "name": element_data.get("name", "unnamed"),
            "description": element_data.get("description", ""),
            "properties": element_data.get("properties", {{}}),
            "relationships": element_data.get("relationships", []),
            "created_at": datetime.now().isoformat(),
            "last_modified": datetime.now().isoformat(),
            "appearances": []  # Track where this element appears
        }}
        
        # Update relationships
        if element_type == "locations" and "connections" in element_data:
            for connected_location in element_data["connections"]:
                self.location_connections[element_id].add(connected_location)
                self.location_connections[connected_location].add(element_id)
        
        return {{
            "success": True,
            "element_id": element_id,
            "element_type": element_type,
            "message": f"Successfully registered {{element_type}} element: {{element_data.get('name', 'unnamed')}}"
        }}
    
    def _generate_element_id(self, element_type: str, element_data: Dict[str, Any]) -> str:
        """Generate unique ID for element."""
        unique_string = f"{{element_type}}_{{element_data.get('name', '')}}_{datetime.now().isoformat()}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:12]
    
    async def _check_world_conflicts(self, element_type: str, element_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for conflicts with existing world elements."""
        conflicts = []
        
        # Name conflicts
        element_name = element_data.get("name", "").lower()
        for existing_id, existing_element in self.world_elements[element_type].items():
            if existing_element["name"].lower() == element_name:
                conflicts.append({{
                    "type": "duplicate_name",
                    "severity": "high",
                    "existing_element": existing_id,
                    "message": f"{{element_type}} with name '{{element_name}}' already exists"
                }})
        
        # Location-specific conflicts
        if element_type == "locations":
            coordinates = element_data.get("properties", {{}}).get("coordinates")
            if coordinates:
                for existing_id, existing_location in self.world_elements["locations"].items():
                    existing_coords = existing_location.get("properties", {{}}).get("coordinates")
                    if existing_coords and self._coordinates_conflict(coordinates, existing_coords):
                        conflicts.append({{
                            "type": "coordinate_overlap",
                            "severity": "high",
                            "existing_element": existing_id,
                            "message": "Location overlaps with existing location"
                        }})
        
        return conflicts
    
    def _coordinates_conflict(self, coord1: Dict[str, float], coord2: Dict[str, float]) -> bool:
        """Check if two coordinates conflict."""
        if not coord1 or not coord2:
            return False
        
        # Simple distance check (in production, use proper geographic calculations)
        distance = math.sqrt(
            (coord1.get("x", 0) - coord2.get("x", 0))**2 +
            (coord1.get("y", 0) - coord2.get("y", 0))**2
        )
        
        return distance < 1.0  # Minimum distance threshold
    
    async def register_character(self, character_data: Dict[str, Any], 
                               character_type: str = "supporting") -> Dict[str, Any]:
        """Register a new character in the story.
        
        Args:
            character_data: Character details
            character_type: Type of character (main, supporting, background)
            
        Returns:
            Dict containing registration result
        """
        if not self.enable_character_tracking:
            return {{"error": "Character tracking is disabled"}}
        
        # Generate character ID
        character_id = self._generate_element_id("character", character_data)
        
        # Validate character data
        validation_result = await self._validate_character_data(character_data)
        if not validation_result["valid"]:
            return {{
                "success": False,
                "character_id": character_id,
                "validation_errors": validation_result["errors"]
            }}
        
        # Register character
        character_entry = {{
            "id": character_id,
            "name": character_data["name"],
            "type": character_type,
            "attributes": {{
                "physical": character_data.get("physical_description", {{}}),
                "personality": character_data.get("personality_traits", []),
                "background": character_data.get("background", ""),
                "motivations": character_data.get("motivations", []),
                "fears": character_data.get("fears", []),
                "skills": character_data.get("skills", [])
            }},
            "relationships": character_data.get("relationships", []),
            "first_appearance": character_data.get("first_appearance", "unknown"),
            "current_status": character_data.get("status", "active"),
            "arc": character_data.get("character_arc", {{}}),
            "created_at": datetime.now().isoformat()
        }}
        
        # Store in appropriate category
        category_key = f"{{character_type}}_characters"
        if category_key in self.character_registry:
            self.character_registry[category_key][character_id] = character_entry
        else:
            self.character_registry["supporting_characters"][character_id] = character_entry
        
        # Initialize character state tracking
        self.character_registry["character_states"][character_id] = {{
            "current_location": character_data.get("current_location"),
            "possessions": character_data.get("possessions", []),
            "knowledge": character_data.get("knowledge", []),
            "emotional_state": character_data.get("emotional_state", "neutral")
        }}
        
        # Register relationships
        for relationship in character_data.get("relationships", []):
            other_character_id = relationship.get("character_id")
            if other_character_id:
                self.character_relationships[character_id][other_character_id] = {{
                    "type": relationship.get("type", "knows"),
                    "description": relationship.get("description", ""),
                    "established": datetime.now().isoformat()
                }}
        
        return {{
            "success": True,
            "character_id": character_id,
            "character_type": character_type,
            "message": f"Successfully registered character: {{character_data['name']}}"
        }}
    
    async def _validate_character_data(self, character_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate character data for consistency."""
        errors = []
        
        # Required fields
        if "name" not in character_data:
            errors.append("Character must have a name")
        
        # Logical consistency checks
        age = character_data.get("physical_description", {{}}).get("age")
        if age:
            # Check age against background
            background_years = len(character_data.get("background", "").split("year"))
            if background_years > age:
                errors.append("Background timeline exceeds character age")
        
        # Skill consistency
        skills = character_data.get("skills", [])
        background = character_data.get("background", "").lower()
        for skill in skills:
            if skill.lower() not in background and "trained" not in background:
                errors.append(f"Skill '{{skill}}' not justified by background")
        
        return {{
            "valid": len(errors) == 0,
            "errors": errors
        }}
    
    async def add_plot_point(self, plot_point: Dict[str, Any], 
                           plot_type: str = "main") -> Dict[str, Any]:
        """Add a new plot point to the story.
        
        Args:
            plot_point: Plot point details
            plot_type: Type of plot (main, subplot)
            
        Returns:
            Dict containing result
        """
        if not self.enable_plot_consistency:
            return {{"error": "Plot consistency tracking is disabled"}}
        
        # Generate plot point ID
        plot_id = self._generate_element_id("plot_point", plot_point)
        
        # Check plot consistency
        consistency_issues = await self._check_plot_consistency(plot_point)
        if consistency_issues:
            return {{
                "success": False,
                "plot_id": plot_id,
                "consistency_issues": consistency_issues,
                "suggestion": "Resolve consistency issues before adding plot point"
            }}
        
        # Add to plot tracker
        plot_entry = {{
            "id": plot_id,
            "type": plot_type,
            "description": plot_point.get("description", ""),
            "involved_characters": plot_point.get("characters", []),
            "location": plot_point.get("location"),
            "timestamp": plot_point.get("timestamp"),
            "consequences": plot_point.get("consequences", []),
            "foreshadowed_by": plot_point.get("foreshadowed_by", []),
            "resolves": plot_point.get("resolves", []),
            "creates_conflict": plot_point.get("creates_conflict", []),
            "themes": plot_point.get("themes", []),
            "added_at": datetime.now().isoformat()
        }}
        
        self.plot_threads["plot_points"].append(plot_entry)
        
        # Update plot structure
        if plot_type == "main":
            self.plot_threads["main_plot"][plot_id] = plot_entry
        else:
            subplot_name = plot_point.get("subplot_name", "unnamed_subplot")
            if subplot_name not in self.plot_threads["subplots"]:
                self.plot_threads["subplots"][subplot_name] = []
            self.plot_threads["subplots"][subplot_name].append(plot_id)
        
        # Track themes
        for theme in plot_point.get("themes", []):
            self.plot_threads["themes"].add(theme)
        
        # Update timeline
        if self.enable_timeline_management and plot_point.get("timestamp"):
            await self._add_to_timeline(plot_entry)
        
        return {{
            "success": True,
            "plot_id": plot_id,
            "plot_type": plot_type,
            "message": "Plot point successfully added"
        }}
    
    async def _check_plot_consistency(self, plot_point: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check plot point for consistency issues."""
        issues = []
        
        # Character availability check
        for character_id in plot_point.get("characters", []):
            character_state = self.character_registry["character_states"].get(character_id, {{}})
            
            # Check if character is alive/active
            if character_state.get("current_status") == "deceased":
                issues.append({{
                    "type": "character_deceased",
                    "severity": "critical",
                    "character": character_id,
                    "message": "Character is marked as deceased"
                }})
            
            # Check location consistency
            char_location = character_state.get("current_location")
            plot_location = plot_point.get("location")
            if char_location and plot_location and char_location != plot_location:
                issues.append({{
                    "type": "location_mismatch",
                    "severity": "high",
                    "character": character_id,
                    "message": f"Character is at {{char_location}}, not {{plot_location}}"
                }})
        
        # Timeline consistency
        if plot_point.get("timestamp"):
            # Check against established timeline
            conflicts = self._check_timeline_conflicts(plot_point["timestamp"])
            issues.extend(conflicts)
        
        # Causal consistency
        if plot_point.get("resolves"):
            for resolved_conflict in plot_point["resolves"]:
                if resolved_conflict not in self.plot_threads["conflicts"]:
                    issues.append({{
                        "type": "unknown_conflict",
                        "severity": "medium",
                        "conflict": resolved_conflict,
                        "message": "Attempting to resolve non-existent conflict"
                    }})
        
        return issues
    
    def _check_timeline_conflicts(self, timestamp: Any) -> List[Dict[str, Any]]:
        """Check for timeline conflicts."""
        conflicts = []
        
        # Simple conflict detection (in production, use more sophisticated time parsing)
        for event in self.timeline["events"]:
            if event.get("timestamp") == timestamp:
                conflicts.append({{
                    "type": "simultaneous_events",
                    "severity": "low",
                    "existing_event": event["id"],
                    "message": "Multiple events at same timestamp"
                }})
        
        return conflicts
    
    async def _add_to_timeline(self, event: Dict[str, Any]) -> None:
        """Add event to timeline maintaining order."""
        self.timeline["events"].append(event)
        
        # Sort chronologically (simplified - in production use proper date parsing)
        self.timeline["chronological_order"] = sorted(
            self.timeline["events"],
            key=lambda x: x.get("timestamp", "")
        )
        
        # Track narrative order (order in which events are revealed)
        self.timeline["narrative_order"].append(event["id"])
    
    async def check_continuity(self, content: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check content for continuity violations.
        
        Args:
            content: Content to check
            context: Context including characters, locations, etc.
            
        Returns:
            Dict containing continuity analysis
        """
        violations = []
        warnings = []
        suggestions = []
        
        # Extract mentioned elements
        mentioned_characters = context.get("characters", [])
        mentioned_locations = context.get("locations", [])
        mentioned_objects = context.get("objects", [])
        timestamp = context.get("timestamp")
        
        # Check character continuity
        for character_id in mentioned_characters:
            char_violations = await self._check_character_continuity(character_id, context)
            violations.extend(char_violations)
        
        # Check world continuity
        for location_id in mentioned_locations:
            world_violations = await self._check_world_continuity(location_id, context)
            violations.extend(world_violations)
        
        # Check temporal continuity
        if timestamp and self.enable_timeline_management:
            temporal_violations = await self._check_temporal_continuity(timestamp, context)
            violations.extend(temporal_violations)
        
        # Apply continuity rules
        for rule_category, rules in self.continuity_rules.items():
            for rule in rules:
                rule_violations = await self._check_rule(rule, content, context)
                if rule_violations:
                    if rule["severity"] == "critical":
                        violations.extend(rule_violations)
                    else:
                        warnings.extend(rule_violations)
        
        # Generate suggestions
        if violations or warnings:
            suggestions = await self._generate_continuity_suggestions(violations, warnings)
        
        return {{
            "continuity_maintained": len(violations) == 0,
            "violations": violations,
            "warnings": warnings,
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }}
    
    async def _check_character_continuity(self, character_id: str, 
                                        context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check character-specific continuity."""
        violations = []
        
        character = None
        for char_type in ["main_characters", "supporting_characters", "background_characters"]:
            if character_id in self.character_registry[char_type]:
                character = self.character_registry[char_type][character_id]
                break
        
        if not character:
            violations.append({{
                "type": "unknown_character",
                "severity": "high",
                "character_id": character_id,
                "message": "Character not found in registry"
            }})
            return violations
        
        # Check character state consistency
        current_state = self.character_registry["character_states"].get(character_id, {{}})
        
        # Knowledge consistency
        referenced_knowledge = context.get("character_knowledge", {{}}).get(character_id, [])
        for knowledge_item in referenced_knowledge:
            if knowledge_item not in current_state.get("knowledge", []):
                violations.append({{
                    "type": "knowledge_violation",
                    "severity": "critical",
                    "character": character["name"],
                    "message": f"Character doesn't know about: {{knowledge_item}}"
                }})
        
        return violations
    
    async def _check_world_continuity(self, location_id: str, 
                                    context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check world element continuity."""
        violations = []
        
        location = self.world_elements["locations"].get(location_id)
        if not location:
            violations.append({{
                "type": "unknown_location",
                "severity": "high",
                "location_id": location_id,
                "message": "Location not found in world database"
            }})
            return violations
        
        # Check location properties
        referenced_properties = context.get("location_properties", {{}}).get(location_id, {{}})
        actual_properties = location.get("properties", {{}})
        
        for prop, value in referenced_properties.items():
            if prop in actual_properties and actual_properties[prop] != value:
                violations.append({{
                    "type": "property_mismatch",
                    "severity": "medium",
                    "location": location["name"],
                    "property": prop,
                    "expected": actual_properties[prop],
                    "found": value,
                    "message": f"Location property mismatch: {{prop}}"
                }})
        
        return violations
    
    async def _check_temporal_continuity(self, timestamp: Any, 
                                       context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check temporal continuity."""
        violations = []
        
        # Check character ages
        for character_id in context.get("characters", []):
            character = self._find_character(character_id)
            if character:
                # Simple age check (in production, use proper date math)
                initial_age = character.get("attributes", {{}}).get("physical", {{}}).get("age", 0)
                time_passed = context.get("time_passed", 0)  # Years
                expected_age = initial_age + time_passed
                
                stated_age = context.get("character_ages", {{}}).get(character_id)
                if stated_age and abs(stated_age - expected_age) > 1:
                    violations.append({{
                        "type": "age_inconsistency",
                        "severity": "high",
                        "character": character["name"],
                        "expected_age": expected_age,
                        "stated_age": stated_age,
                        "message": "Character age doesn't match timeline"
                    }})
        
        return violations
    
    def _find_character(self, character_id: str) -> Optional[Dict[str, Any]]:
        """Find character in any category."""
        for char_type in ["main_characters", "supporting_characters", "background_characters"]:
            if character_id in self.character_registry[char_type]:
                return self.character_registry[char_type][character_id]
        return None
    
    async def _check_rule(self, rule: Dict[str, Any], content: str, 
                        context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check specific continuity rule."""
        violations = []
        
        # Rule-specific checks would be implemented here
        # This is a simplified example
        if rule["rule"] == "causality" and context.get("violates_causality"):
            violations.append({{
                "type": "causality_violation",
                "severity": rule["severity"],
                "rule": rule["rule"],
                "message": rule["description"]
            }})
        
        return violations
    
    async def _generate_continuity_suggestions(self, violations: List[Dict[str, Any]], 
                                             warnings: List[Dict[str, Any]]) -> List[str]:
        """Generate suggestions to fix continuity issues."""
        suggestions = []
        
        # Group violations by type
        violation_types = defaultdict(list)
        for violation in violations:
            violation_types[violation["type"]].append(violation)
        
        # Generate type-specific suggestions
        if "knowledge_violation" in violation_types:
            suggestions.append("Add scene where character learns this information")
            
        if "location_mismatch" in violation_types:
            suggestions.append("Add travel scene or adjust character location")
            
        if "age_inconsistency" in violation_types:
            suggestions.append("Adjust timeline or character age references")
            
        if "unknown_character" in violation_types:
            suggestions.append("Introduce character before this scene")
        
        # General suggestions
        if len(violations) > 3:
            suggestions.append("Consider reviewing overall story continuity")
        
        return suggestions
    
    async def generate_world_summary(self, include_details: bool = False) -> Dict[str, Any]:
        """Generate summary of the created world.
        
        Args:
            include_details: Whether to include detailed information
            
        Returns:
            Dict containing world summary
        """
        summary = {{
            "world_stats": {{
                "total_locations": sum(len(self.world_elements[cat]) for cat in ["locations", "geography"]),
                "total_characters": sum(len(self.character_registry[cat]) 
                                      for cat in ["main_characters", "supporting_characters", "background_characters"]),
                "total_cultures": len(self.world_elements["cultures"]),
                "plot_points": len(self.plot_threads["plot_points"]),
                "timeline_events": len(self.timeline["events"])
            }},
            "themes": list(self.plot_threads["themes"]),
            "active_conflicts": len([c for c in self.plot_threads["conflicts"].values() if not c.get("resolved")]),
            "world_building_completeness": self._calculate_world_completeness()
        }}
        
        if include_details:
            summary["main_characters"] = [
                {{
                    "name": char["name"],
                    "type": char["type"],
                    "current_status": self.character_registry["character_states"].get(char["id"], {{}}).get("current_status", "unknown")
                }}
                for char in self.character_registry["main_characters"].values()
            ]
            
            summary["key_locations"] = [
                {{
                    "name": loc["name"],
                    "description": loc["description"][:100] + "..." if len(loc["description"]) > 100 else loc["description"]
                }}
                for loc in list(self.world_elements["locations"].values())[:5]
            ]
        
        return summary
    
    def _calculate_world_completeness(self) -> float:
        """Calculate how complete the world-building is."""
        total_categories = len(self.world_elements)
        filled_categories = sum(1 for cat in self.world_elements.values() if cat)
        
        return round(filled_categories / total_categories * 100, 1) if total_categories > 0 else 0.0
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json",
            "import hashlib", 
            "import math",
            "import random",
            "from collections import defaultdict",
            "from datetime import datetime",
            "from typing import Dict, Any, List, Optional, Tuple, Set"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize creative continuity system
        self._initialize_creative_continuity()
        self.continuity_tracking_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate creative continuity configuration."""
        # Boolean validations
        boolean_options = ['enable_worldbuilding', 'enable_character_tracking', 
                          'enable_plot_consistency', 'enable_timeline_management']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Validate creative domains
        creative_domains = config.get('creative_domains', [])
        if not isinstance(creative_domains, list):
            logger.error("creative_domains must be a list")
            return False
        
        valid_domains = ['fiction', 'screenplay', 'game', 'comic', 'animation', 
                        'theater', 'podcast', 'interactive']
        for domain in creative_domains:
            if domain not in valid_domains:
                logger.warning(f"Unknown creative domain: {domain}")
        
        return True