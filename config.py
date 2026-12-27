import os

SUPPORTED_MODELS = (
    "local-keyword-sim-v1",
    "local-summary-sim-v1",
    "local-strict-sim-v1",
)

SUPPORTED_OUTPUT_FORMATS = ("text", "json")

SUPPORTED_EXTENSIONS = (".txt", ".csv", ".pdf")

APP_CONFIG = {
    "app_name": "AI Knowledge Assistant",
    "model_name": SUPPORTED_MODELS[0],     
    "temperature": 0.3,                     
    "max_tokens": 512,                      
    "user_name": "Student User",           
    "user_id": "user_001",                   
    "memory_enabled": True,                  
    "output_format": SUPPORTED_OUTPUT_FORMATS[0],
    "knowledge_folder": "knowledge_base",    
    "history_file": "history.json",          
    "cost_per_1k_tokens": 0.002,            
}


def get_api_key_status():
    api_key = os.getenv("API_KEY")
    if api_key:
        return "Configured via environment variable (not needed in local mode)"
    return "Not set (running in local simulated mode)"


def display_configuration(config=None):
    cfg = config or APP_CONFIG
    print("\n" + "=" * 55)
    print(f"  {cfg['app_name']} - Active Configuration")
    print("=" * 55)
    print(f"  User Name         : {cfg['user_name']} ({cfg['user_id']})")
    print(f"  Active Model      : {cfg['model_name']} [Simulated Local Mode]")
    print(f"  Temperature       : {cfg['temperature']}")
    print(f"  Max Token Limit   : {cfg['max_tokens']}")
    print(f"  Memory Enabled    : {cfg['memory_enabled']}")
    print(f"  Output Format     : {cfg['output_format']}")
    print(f"  Knowledge Folder  : {cfg['knowledge_folder']}")
    print(f"  History File      : {cfg['history_file']}")
    print(f"  API Key Status    : {get_api_key_status()}")
    print("-" * 55)
    print(f"  Supported Models  : {', '.join(SUPPORTED_MODELS)}")
    print(f"  Supported Formats : {', '.join(SUPPORTED_OUTPUT_FORMATS)}")
    print(f"  Supported Files   : {', '.join(SUPPORTED_EXTENSIONS)}")
    print("=" * 55 + "\n")
