"""Multi-target attack mode for batch processing."""

import time
from rich.console import Console
from rich.table import Table

console = Console()

class MultiTargetAttack:
    def __init__(self, max_targets=5):
        self.max_targets = max_targets
        self.results = []
    
    def select_targets(self, networks, count=None):
        """Select multiple targets from network list."""
        if count is None:
            count = min(self.max_targets, len(networks))
        
        # Sort by signal strength and take top N
        sorted_networks = sorted(networks, key=lambda x: x['power'], reverse=True)
        targets = sorted_networks[:count]
        
        console.print(f"\n[bold cyan]Multi-Target Mode: Attacking {len(targets)} networks[/bold cyan]\n")
        
        # Display targets
        table = Table(title="Selected Targets")
        table.add_column("#", style="cyan")
        table.add_column("SSID", style="green")
        table.add_column("BSSID", style="yellow")
        table.add_column("PWR", style="blue")
        table.add_column("ENC", style="red")
        
        for idx, target in enumerate(targets, 1):
            table.add_row(
                str(idx),
                target['ssid'],
                target['bssid'],
                str(target['power']),
                target['encryption']
            )
        
        console.print(table)
        console.print()
        
        return targets
    
    def attack_all(self, targets, attack_function):
        """Attack all targets sequentially."""
        total = len(targets)
        
        for idx, target in enumerate(targets, 1):
            console.print(f"\n[bold magenta]═══ Target {idx}/{total}: {target['ssid']} ═══[/bold magenta]\n")
            
            start_time = time.time()
            password = attack_function(target)
            duration = int(time.time() - start_time)
            
            result = {
                'ssid': target['ssid'],
                'bssid': target['bssid'],
                'encryption': target['encryption'],
                'password': password,
                'duration': duration,
                'success': password is not None
            }
            
            self.results.append(result)
            
            if password:
                console.print(f"\n[green]✓ {target['ssid']}: {password}[/green]")
            else:
                console.print(f"\n[red]✗ {target['ssid']}: Failed[/red]")
            
            # Brief pause between targets
            if idx < total:
                console.print("\n[dim]Waiting 5 seconds before next target...[/dim]")
                time.sleep(5)
        
        return self.results
    
    def generate_report(self):
        """Generate summary report of all attacks."""
        console.print("\n[bold cyan]═══════════════════════════════════════[/bold cyan]")
        console.print("[bold cyan]      MULTI-TARGET ATTACK SUMMARY      [/bold cyan]")
        console.print("[bold cyan]═══════════════════════════════════════[/bold cyan]\n")
        
        successful = [r for r in self.results if r['success']]
        failed = [r for r in self.results if not r['success']]
        
        console.print(f"[green]✓ Successful: {len(successful)}/{len(self.results)}[/green]")
        console.print(f"[red]✗ Failed: {len(failed)}/{len(self.results)}[/red]\n")
        
        if successful:
            console.print("[bold green]Cracked Networks:[/bold green]")
            for result in successful:
                console.print(f"  • {result['ssid']}: [green]{result['password']}[/green] ({result['duration']}s)")
        
        if failed:
            console.print(f"\n[bold red]Failed Networks:[/bold red]")
            for result in failed:
                console.print(f"  • {result['ssid']}")
        
        console.print()
        
        return self.results
