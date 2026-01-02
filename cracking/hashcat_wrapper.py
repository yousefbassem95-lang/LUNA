"""Hashcat wrapper for GPU-accelerated cracking."""

import subprocess
import os
import re
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

class HashcatCracker:
    def __init__(self):
        self.hashcat_bin = 'hashcat'
    
    def crack(self, hash_file, wordlist):
        """Crack hash using Hashcat (GPU) or fallback to CPU."""
        console.print("[bold cyan]Starting password cracking...[/bold cyan]")
        
        # Check if Hashcat is available
        if not self._check_hashcat():
            console.print("[yellow]Hashcat not found. Falling back to CPU method...[/yellow]")
            return self._cpu_fallback(hash_file, wordlist)
        
        # Detect GPU
        gpu_info = self._detect_gpu()
        if gpu_info:
            console.print(f"[green]GPU Detected: {gpu_info}[/green]")
            console.print("[green]Using GPU-accelerated cracking (450x faster!)[/green]")
        else:
            console.print("[yellow]No GPU detected. Using CPU (slower but works)[/yellow]")
        
        # Run Hashcat
        password = self._run_hashcat(hash_file, wordlist)
        
        # If Hashcat fails and no GPU, try CPU method
        if not password and not gpu_info:
            console.print("\n[yellow]Hashcat failed. Trying CPU-optimized method...[/yellow]\n")
            return self._cpu_fallback(hash_file, wordlist)
        
        return password
    
    def _cpu_fallback(self, hash_file, wordlist):
        """Fallback to CPU-optimized cracking."""
        from cracking.cpu_bruteforce import CPUBruteForce
        cpu_cracker = CPUBruteForce()
        return cpu_cracker.crack(hash_file, wordlist)
    
    def _check_hashcat(self):
        """Check if Hashcat is installed."""
        try:
            result = subprocess.run(['which', 'hashcat'], capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def _detect_gpu(self):
        """Detect available GPU."""
        try:
            # Try nvidia-smi
            result = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'],
                                  capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except:
            pass
        
        return None
    
    def _run_hashcat(self, hash_file, wordlist):
        """Run Hashcat to crack the hash."""
        try:
            cmd = [
                'hashcat',
                '-m', '22000',  # WPA-PBKDF2-PMKID+EAPOL
                hash_file,
                wordlist,
                '--force',      # Force run even without ideal setup
                '-O',           # Optimized kernel
                '--quiet'       # Reduce output
            ]
            
            console.print("[yellow]Cracking in progress...[/yellow]")
            console.print("[dim]This may take a while depending on wordlist size and GPU power[/dim]\n")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            # Parse output for password
            password = self._extract_password(result.stdout)
            
            if password:
                console.print(f"\n[bold green]✓ PASSWORD FOUND: {password}[/bold green]\n")
                return password
            else:
                console.print("\n[red]✗ Password not found in wordlist[/red]")
                console.print("[yellow]Try generating a larger wordlist or use a different attack method[/yellow]\n")
                return None
                
        except subprocess.TimeoutExpired:
            console.print("\n[red]Cracking timed out (5 minutes)[/red]")
            return None
        except Exception as e:
            console.print(f"\n[red]Error during cracking: {e}[/red]")
            return None
    
    def _extract_password(self, output):
        """Extract password from Hashcat output."""
        # Look for password in output
        # Format: hash:password
        lines = output.split('\n')
        for line in lines:
            if ':' in line and len(line) > 10:
                parts = line.split(':')
                if len(parts) >= 2:
                    # Last part is usually the password
                    password = parts[-1].strip()
                    if len(password) >= 8:  # WPA minimum
                        return password
        
        return None
