"""Monitor mode management for wireless adapters."""

import subprocess
import re

class MonitorMode:
    def __init__(self, interface):
        self.interface = interface
        self.monitor_interface = None
        self.original_mode = None
    
    def enable(self):
        """Enable monitor mode on the wireless interface."""
        try:
            # Kill interfering processes
            subprocess.run(['airmon-ng', 'check', 'kill'], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL)
            
            # Enable monitor mode
            result = subprocess.run(['airmon-ng', 'start', self.interface],
                                  capture_output=True, text=True)
            
            # Extract monitor interface name
            output = result.stdout
            match = re.search(r'monitor mode (?:vif )?enabled (?:for|on) (\w+)', output, re.IGNORECASE)
            
            if match:
                self.monitor_interface = match.group(1)
                return self.monitor_interface
            
            # Fallback: try common naming patterns
            possible_names = [
                f"{self.interface}mon",
                f"{self.interface}mon0",
                "wlan0mon",
                "wlan1mon"
            ]
            
            for name in possible_names:
                if self._interface_exists(name):
                    self.monitor_interface = name
                    return self.monitor_interface
            
            # If we get here, monitor mode failed
            self._show_monitor_mode_error()
            return None
            
        except FileNotFoundError:
            self._show_airmon_not_found()
            return None
        except Exception as e:
            print(f"Error enabling monitor mode: {e}")
            self._show_monitor_mode_error()
            return None
    
    def disable(self):
        """Disable monitor mode and restore original interface."""
        try:
            if self.monitor_interface:
                subprocess.run(['airmon-ng', 'stop', self.monitor_interface],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
                
                # Restart NetworkManager
                subprocess.run(['systemctl', 'start', 'NetworkManager'],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"Error disabling monitor mode: {e}")
    
    def _interface_exists(self, interface):
        """Check if a network interface exists."""
        try:
            result = subprocess.run(['ip', 'link', 'show', interface],
                                  capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def _show_monitor_mode_error(self):
        """Show helpful error message for monitor mode failure."""
        from rich.console import Console
        console = Console()
        
        console.print("\n[red]❌ Failed to enable monitor mode[/red]")
        console.print("[yellow]💡 Troubleshooting Steps:[/yellow]")
        console.print("  1. Check if adapter supports monitor mode:")
        console.print("     [dim]iwconfig[/dim]")
        console.print("  2. Kill interfering processes:")
        console.print("     [dim]sudo airmon-ng check kill[/dim]")
        console.print("  3. Manually enable monitor mode:")
        console.print(f"     [dim]sudo airmon-ng start {self.interface}[/dim]")
        console.print("  4. Try a different wireless adapter")
        console.print("     [dim]Recommended: Alfa AWUS036ACH or TP-Link TL-WN722N[/dim]\n")
    
    def _show_airmon_not_found(self):
        """Show error when airmon-ng is not installed."""
        from rich.console import Console
        console = Console()
        
        console.print("\n[red]❌ airmon-ng not found[/red]")
        console.print("[yellow]💡 Install aircrack-ng suite:[/yellow]")
        console.print("  [dim]sudo apt update[/dim]")
        console.print("  [dim]sudo apt install aircrack-ng[/dim]\n")
