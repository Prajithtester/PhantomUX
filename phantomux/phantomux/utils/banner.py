from rich.console import Console
from rich.panel import Panel

console = Console()

def p_banner():
    banner_text = """
       ____  __  ______    _   __________  __  ____  __  __   
    / __ \/ / / / __ \  / | / /_  __/ __ \/  |/  / / / / | / / 
   / /_/ / /_/ / /_/ / /  |/ / / / / / / / /|_/ / / / /  |/ /  
   / ____/ __  / __  | / /|  / / / / /_/ / /  / / /_/ / /|  /   
  /_/   /_/ /_/_/ |_| /_/ |_/ /_/  \____/_/  /_/\____/_/ |_/    
                                                                
"""
    return Panel(banner_text, style="cyan", border_style="bold blue")

def print_banner():
    console.print(p_banner())
