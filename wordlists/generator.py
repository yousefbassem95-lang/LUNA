"""Smart wordlist generation based on target characteristics."""

import os
import itertools
from rich.console import Console

console = Console()

class WordlistGenerator:
    def __init__(self):
        self.wordlist_file = "generated_wordlist.txt"
    
    def generate(self, target, use_rockyou=False):
        """Generate intelligent wordlist based on target."""
        console.print("[bold cyan]Generating intelligent wordlist...[/bold cyan]")
        
        ssid = target['ssid']
        bssid = target['bssid']
        
        wordlist = set()
        
        # 1. SSID-based patterns
        ssid_words = self._generate_ssid_patterns(ssid)
        wordlist.update(ssid_words)
        console.print(f"[green]✓ SSID-based patterns: {len(ssid_words)} words[/green]")
        
        # 2. Common passwords
        common_words = self._get_common_passwords()
        wordlist.update(common_words)
        console.print(f"[green]✓ Common passwords: {len(common_words)} words[/green]")
        
        # 3. Number combinations
        number_words = self._generate_number_combinations()
        wordlist.update(number_words)
        console.print(f"[green]✓ Number combinations: {len(number_words)} words[/green]")
        
        # 4. Rockyou.txt (if available and requested)
        if use_rockyou:
            rockyou_words = self._load_rockyou(limit=10000)
            if rockyou_words:
                wordlist.update(rockyou_words)
                console.print(f"[green]✓ Rockyou.txt: {len(rockyou_words)} words[/green]")
        
        # Write to file
        with open(self.wordlist_file, 'w') as f:
            for word in sorted(wordlist):
                f.write(word + '\n')
        
        console.print(f"[green]✓ Total wordlist size: {len(wordlist)} words[/green]")
        
        return self.wordlist_file
    
    def _generate_ssid_patterns(self, ssid):
        """Generate patterns based on SSID."""
        patterns = set()
        
        if not ssid or ssid == '<Hidden>':
            return patterns
        
        # Clean SSID
        clean_ssid = ssid.replace(' ', '').replace('-', '').replace('_', '')
        
        # Basic variations
        patterns.add(ssid)
        patterns.add(clean_ssid)
        patterns.add(ssid.lower())
        patterns.add(ssid.upper())
        patterns.add(clean_ssid.lower())
        patterns.add(clean_ssid.upper())
        
        # With common suffixes
        suffixes = ['123', '1234', '12345', '123456', '2024', '2023', '2022', 
                   'wifi', 'admin', 'password', '!', '@123', '_2024']
        
        for suffix in suffixes:
            patterns.add(clean_ssid + suffix)
            patterns.add(clean_ssid.lower() + suffix)
            patterns.add(ssid + suffix)
        
        # Leet speak
        leet_map = {'a': '@', 'e': '3', 'i': '1', 'o': '0', 's': '$', 't': '7'}
        leet_ssid = clean_ssid.lower()
        for char, leet in leet_map.items():
            leet_ssid = leet_ssid.replace(char, leet)
        patterns.add(leet_ssid)
        
        return patterns
    
    def _get_common_passwords(self):
        """Get common WiFi passwords."""
        common = [
            'password', 'Password', 'PASSWORD', 'Password123',
            '12345678', '123456789', '1234567890',
            'admin', 'Admin', 'ADMIN', 'admin123', 'Admin123',
            'qwerty', 'Qwerty', 'QWERTY', 'qwerty123',
            'welcome', 'Welcome', 'WELCOME', 'Welcome123',
            'letmein', 'Letmein', 'LETMEIN',
            'password123', 'Password@123',
            'wifi', 'Wifi', 'WIFI', 'wifi123', 'Wifi123',
            'internet', 'Internet', 'INTERNET',
            'changeme', 'Changeme', 'CHANGEME',
            'default', 'Default', 'DEFAULT',
            'guest', 'Guest', 'GUEST',
            'root', 'Root', 'ROOT',
            'toor', 'Toor', 'TOOR',
            'network', 'Network', 'NETWORK',
            'wireless', 'Wireless', 'WIRELESS'
        ]
        
        # Add years
        for year in range(2020, 2026):
            common.append(str(year))
            common.append(f'password{year}')
            common.append(f'wifi{year}')
            common.append(f'admin{year}')
            common.append(f'Password{year}!')
            common.append(f'Wifi{year}!')
        
        # Add months
        months = ['January', 'February', 'March', 'April', 'May', 'June',
                 'July', 'August', 'September', 'October', 'November', 'December']
        for month in months:
            common.append(month + '2024')
            common.append(month.lower() + '2024')
        
        # Add common keyboard patterns
        patterns = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm', '1qaz2wsx', 'qazwsxedc']
        common.extend(patterns)
        
        return set(common)
    
    def _generate_number_combinations(self):
        """Generate common number combinations."""
        numbers = set()
        
        # 8-digit combinations (minimum WPA length)
        for i in range(10):
            numbers.add(str(i) * 8)  # 00000000, 11111111, etc.
        
        # Sequential numbers
        numbers.add('12345678')
        numbers.add('87654321')
        numbers.add('01234567')
        numbers.add('76543210')
        
        # Phone-like patterns
        for area in ['555', '123', '000']:
            numbers.add(area + '12345')
            numbers.add(area + '54321')
        
        return numbers
    
    def _load_rockyou(self, limit=10000):
        """Load words from rockyou.txt if available."""
        rockyou_paths = [
            '/usr/share/wordlists/rockyou.txt',
            '/usr/share/wordlists/rockyou.txt.gz',
            'rockyou.txt'
        ]
        
        for path in rockyou_paths:
            if os.path.exists(path):
                try:
                    words = set()
                    count = 0
                    
                    # Handle gzipped file
                    if path.endswith('.gz'):
                        import gzip
                        with gzip.open(path, 'rt', encoding='latin-1', errors='ignore') as f:
                            for line in f:
                                word = line.strip()
                                if len(word) >= 8:  # WPA minimum
                                    words.add(word)
                                    count += 1
                                    if count >= limit:
                                        break
                    else:
                        with open(path, 'r', encoding='latin-1', errors='ignore') as f:
                            for line in f:
                                word = line.strip()
                                if len(word) >= 8:  # WPA minimum
                                    words.add(word)
                                    count += 1
                                    if count >= limit:
                                        break
                    
                    return words
                except Exception as e:
                    continue
        
        return set()
    
    def cleanup(self):
        """Clean up generated wordlist."""
        if os.path.exists(self.wordlist_file):
            try:
                os.remove(self.wordlist_file)
            except:
                pass
