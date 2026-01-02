"""WiFi network scanner using Scapy."""

from scapy.all import *
from collections import defaultdict
import time

class WiFiScanner:
    def __init__(self, interface):
        self.interface = interface
        self.networks = {}
        self.clients = defaultdict(set)
    
    def packet_handler(self, pkt):
        """Process captured packets."""
        if pkt.haslayer(Dot11Beacon):
            # Access Point beacon
            bssid = pkt[Dot11].addr2
            ssid = pkt[Dot11Elt].info.decode('utf-8', errors='ignore')
            
            try:
                channel = int(ord(pkt[Dot11Elt:3].info))
            except:
                channel = 0
            
            # Get signal strength
            try:
                power = pkt.dBm_AntSignal
            except:
                power = -100
            
            # Determine encryption
            cap = pkt.sprintf("{Dot11Beacon:%Dot11Beacon.cap%}")
            encryption = self._get_encryption(pkt, cap)
            
            self.networks[bssid] = {
                'ssid': ssid if ssid else '<Hidden>',
                'bssid': bssid,
                'channel': channel,
                'power': power,
                'encryption': encryption,
                'clients': 0
            }
        
        elif pkt.haslayer(Dot11):
            # Track clients
            if pkt.type == 2:  # Data frame
                bssid = pkt.addr1
                client = pkt.addr2
                if bssid in self.networks:
                    self.clients[bssid].add(client)
    
    def _get_encryption(self, pkt, cap):
        """Determine encryption type."""
        if 'privacy' not in cap:
            return 'Open'
        
        try:
            if pkt.haslayer(RSN):
                # WPA2/WPA3
                rsn = pkt[RSN]
                if 'SAE' in str(rsn):
                    return 'WPA3'
                return 'WPA2'
            elif pkt.haslayer(WPA):
                return 'WPA'
            else:
                return 'WEP'
        except:
            return 'WPA/WPA2'
    
    def scan(self, duration=10):
        """Scan for WiFi networks."""
        from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[bold cyan]Scanning networks..."),
            TimeElapsedColumn(),
            console=console
        ) as progress:
            task = progress.add_task("scan", total=None)
            
            # Sniff packets
            sniff(iface=self.interface, prn=self.packet_handler, timeout=duration, store=False)
        
        # Update client counts
        for bssid, clients in self.clients.items():
            if bssid in self.networks:
                self.networks[bssid]['clients'] = len(clients)
        
        # Return sorted by signal strength
        networks_list = list(self.networks.values())
        networks_list.sort(key=lambda x: x['power'], reverse=True)
        
        console.print(f"[green]✓ Found {len(networks_list)} networks[/green]\n")
        
        return networks_list
