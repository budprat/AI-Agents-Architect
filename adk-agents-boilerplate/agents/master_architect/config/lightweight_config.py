"""
Lightweight configuration for Master Architect
Disables heavy ML modules and uses minimal resources
"""

LIGHTWEIGHT_CONFIG = {
    "model": "gpt-4o-mini",  # Smaller, faster model
    "temperature": 0.7,
    "max_tokens": 2048,
    
    # Module settings - all disabled by default
    "modules": {
        "rag": {
            "enabled": False,
            "lazy_load": True,
            "chunk_size": 256,  # Smaller chunks
            "embedding_model": "all-MiniLM-L6-v2"  # Smaller model
        },
        "mcp": {
            "enabled": False,
            "lazy_load": True
        },
        "multimodal": {
            "enabled": False,
            "lazy_load": True
        },
        "emotional_intelligence": {
            "enabled": False,
            "lazy_load": True
        },
        "bias_detection": {
            "enabled": False,
            "lazy_load": True
        },
        "streaming": {
            "enabled": True,  # Keep streaming enabled
            "buffer_size": 512
        }
    },
    
    # Memory optimization settings
    "memory_optimization": {
        "max_memory_mb": 512,
        "gc_interval": 10,  # Garbage collect every 10 messages
        "cache_size": 100,  # Limit cache size
        "lazy_imports": True,
        "preload_models": False
    },
    
    # Workflow settings
    "workflow": {
        "enable_full_workflow": False,  # Start with simple mode
        "max_iterations": 3,
        "timeout": 30
    },
    
    # Sub-agent settings
    "sub_agents": {
        "enabled": False,  # Disable by default
        "lazy_load": True,
        "max_concurrent": 1
    }
}

def get_lightweight_config():
    """Get the lightweight configuration"""
    return LIGHTWEIGHT_CONFIG.copy()

def enable_feature(config: dict, feature: str):
    """Enable a specific feature in the config"""
    if feature in config["modules"]:
        config["modules"][feature]["enabled"] = True
    return config

def enable_ml_features(config: dict):
    """Enable ML-related features"""
    ml_features = ["rag", "emotional_intelligence", "bias_detection"]
    for feature in ml_features:
        config = enable_feature(config, feature)
    return config