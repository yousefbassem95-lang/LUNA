"""Custom wordlist and mask attack support."""

import itertools
import string
from rich.console import Console

console = Console()

class CustomWordlist:
    def __init__(self):
        self.wordlist_file = "custom_wordlist.txt"
    
    def generate_from_mask(self, mask, output_file=None):
        """
        Generate wordlist from mask pattern.
        
        Mask syntax:
        - ? = any character
        - d = digit (0-9)
        - l = lowercase letter
        - u = uppercase letter
        - s = special character
        
        Example: "Wifi?d?d?d?d" generates Wifi0000-Wifi9999
        """
        if output_file is None:
            output_file = self.wordlist_file
        
        console.print(f"[cyan]Generating wordlist from mask: {mask}[/cyan]")
        
        # Parse mask
        charset_map = {
            'd': string.digits,
            'l': string.ascii_lowercase,
            'u': string.ascii_uppercase,
            's': '!@#$%^&*',
            '?': string.ascii_letters + string.digits
        }
        
        # Build character sets for each position
        charsets = []
        i = 0
        static_prefix = ""
        
        while i < len(mask):
            if mask[i] == '?':
                if i + 1 < len(mask) and mask[i + 1] in charset_map:
                    charsets.append(charset_map[mask[i + 1]])
                    i += 2
                else:
                    charsets.append(charset_map['?'])
                    i += 1
            else:
                # Static character
                if not charsets:
                    static_prefix += mask[i]
                else:
                    charsets.append([mask[i]])
                i += 1
        
        # Generate combinations
        count = 0
        max_combinations = 100000  # Limit to prevent memory issues
        
        with open(output_file, 'w') as f:
            for combo in itertools.product(*charsets):
                if count >= max_combinations:
                    console.print(f"[yellow]⚠ Reached limit of {max_combinations} combinations[/yellow]")
                    break
                
                password = static_prefix + ''.join(combo)
                if len(password) >= 8:  # WPA minimum
                    f.write(password + '\n')
                    count += 1
        
        console.print(f"[green]✓ Generated {count} passwords[/green]")
        return output_file
    
    def generate_from_pattern(self, base, min_len=8, max_len=12):
        """
        Generate variations of a base word.
        
        Example: "wifi" -> wifi123, Wifi2024, WIFI!, etc.
        """
        console.print(f"[cyan]Generating variations of: {base}[/cyan]")
        
        variations = set()
        
        # Case variations
        variations.add(base)
        variations.add(base.lower())
        variations.add(base.upper())
        variations.add(base.capitalize())
        
        # With numbers
        for num in range(100):
            variations.add(base + str(num))
            variations.add(base.capitalize() + str(num))
        
        # With years
        for year in range(2020, 2026):
            variations.add(base + str(year))
            variations.add(base.capitalize() + str(year))
            variations.add(base.upper() + str(year))
        
        # With special chars
        for char in ['!', '@', '#', '$', '123', '1234']:
            variations.add(base + char)
            variations.add(base.capitalize() + char)
        
        # Filter by length
        valid = [v for v in variations if min_len <= len(v) <= max_len]
        
        with open(self.wordlist_file, 'w') as f:
            for word in sorted(valid):
                f.write(word + '\n')
        
        console.print(f"[green]✓ Generated {len(valid)} variations[/green]")
        return self.wordlist_file
