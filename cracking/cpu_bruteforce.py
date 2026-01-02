"""CPU-optimized brute force attack using aircrack-ng."""

import subprocess
import os
import multiprocessing
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn

console = Console()

class CPUBruteForce:
    def __init__(self):
        self.cpu_count = multiprocessing.cpu_count()
    
    def crack(self, hash_file, wordlist):
        """Crack hash using CPU-optimized aircrack-ng."""
        console.print("[bold cyan]Starting CPU-optimized brute force...[/bold cyan]")
        console.print(f"[green]CPU Cores Detected: {self.cpu_count}[/green]")
        console.print("[yellow]Using aircrack-ng (optimized for CPU)[/yellow]\n")
        
        # Check if aircrack-ng is available
        if not self._check_aircrack():
            console.print("[red]aircrack-ng not found. Install with: sudo apt install aircrack-ng[/red]")
            return None
        
        # Convert hash file to .cap format if needed
        cap_file = self._prepare_cap_file(hash_file)
        
        if not cap_file:
            console.print("[red]Failed to prepare capture file[/red]")
            return None
        
        # Run aircrack-ng
        password = self._run_aircrack(cap_file, wordlist)
        
        return password
    
    def _check_aircrack(self):
        """Check if aircrack-ng is installed."""
        try:
            result = subprocess.run(['which', 'aircrack-ng'], capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def _prepare_cap_file(self, hash_file):
        """Convert hash file to .cap format if needed."""
        # If already a .cap file, use it
        if hash_file.endswith('.cap'):
            return hash_file
        
        # Check if corresponding .cap file exists
        cap_files = ['handshake-01.cap', 'pmkid_capture.pcapng']
        for cap in cap_files:
            if os.path.exists(cap):
                return cap
        
        return None
    
    def _run_aircrack(self, cap_file, wordlist):
        """Run aircrack-ng to crack the password."""
        try:
            cmd = [
                'aircrack-ng',
                cap_file,
                '-w', wordlist,
                '-l', 'cracked_password.txt'  # Output file
            ]
            
            console.print("[yellow]Cracking in progress...[/yellow]")
            console.print("[dim]This may take a while depending on wordlist size[/dim]\n")
            
            # Run with real-time output
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            # Monitor output
            for line in process.stdout:
                if 'KEY FOUND' in line:
                    # Extract password
                    password = self._extract_password_from_line(line)
                    if password:
                        console.print(f"\n[bold green]✓ PASSWORD FOUND: {password}[/bold green]\n")
                        return password
                elif 'Tested' in line:
                    # Show progress
                    console.print(f"[dim]{line.strip()}[/dim]", end='\r')
            
            process.wait()
            
            # Check output file
            if os.path.exists('cracked_password.txt'):
                with open('cracked_password.txt', 'r') as f:
                    password = f.read().strip()
                    if password:
                        os.remove('cracked_password.txt')
                        return password
            
            console.print("\n[red]✗ Password not found in wordlist[/red]\n")
            return None
            
        except Exception as e:
            console.print(f"\n[red]Error during cracking: {e}[/red]")
            return None
    
    def _extract_password_from_line(self, line):
        """Extract password from aircrack-ng output line."""
        import re
        # Format: KEY FOUND! [ password ]
        match = re.search(r'KEY FOUND!\s*\[\s*([^\]]+)\s*\]', line)
        if match:
            return match.group(1).strip()
        return None
