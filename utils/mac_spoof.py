"""MAC address spoofing for stealth operations."""

import subprocess
import random
import re

class MACSpoofing:
    def __init__(self, interface):
        self.interface = interface
        self.original_mac = None
    
    def get_current_mac(self):
        """Get current MAC address."""
        try:
            result = subprocess.run(['ip', 'link', 'show', self.interface],
                                  capture_output=True, text=True)
            match = re.search(r'link/ether ([0-9a-f:]{17})', result.stdout)
            if match:
                return match.group(1)
        except:
            pass
        return None
    
    def randomize_mac(self):
        """Randomize MAC address for stealth."""
        self.original_mac = self.get_current_mac()
        
        # Generate random MAC (locally administered)
        mac = [0x00, random.randint(0x00, 0x7f), random.randint(0x00, 0xff),
               random.randint(0x00, 0xff), random.randint(0x00, 0xff), random.randint(0x00, 0xff)]
        
        new_mac = ':'.join(map(lambda x: "%02x" % x, mac))
        
        try:
            # Bring interface down
            subprocess.run(['ip', 'link', 'set', self.interface, 'down'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Change MAC
            subprocess.run(['ip', 'link', 'set', self.interface, 'address', new_mac],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Bring interface up
            subprocess.run(['ip', 'link', 'set', self.interface, 'up'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            return new_mac
        except:
            return None
    
    def restore_mac(self):
        """Restore original MAC address."""
        if self.original_mac:
            try:
                subprocess.run(['ip', 'link', 'set', self.interface, 'down'],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(['ip', 'link', 'set', self.interface, 'address', self.original_mac],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(['ip', 'link', 'set', self.interface, 'up'],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except:
                pass
