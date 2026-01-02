"""Intelligent attack selection based on target characteristics."""

class AttackSelector:
    def select_best_attack(self, target):
        """
        Select the best attack method based on target characteristics.
        
        Priority order (fastest to slowest):
        1. WPS Pixie Dust (if WPS enabled) - INSTANT
        2. PMKID (if WPA2) - FAST
        3. Handshake Capture (if clients connected) - MEDIUM
        4. WPA3 Downgrade (if WPA3) - SLOW
        5. Evil Twin (fallback) - SOCIAL ENGINEERING
        """
        encryption = target['encryption']
        clients = target['clients']
        
        # WPS Pixie Dust (check will be done in attack module)
        # This is the fastest method if available
        if 'WPA' in encryption:
            # WPS check will be done during execution
            # Return WPS as first choice for WPA/WPA2
            return "WPS Pixie Dust"
        
        # PMKID attack (fastest for WPA2)
        if 'WPA2' in encryption:
            return "PMKID Attack"
        
        # Handshake capture (if clients connected)
        if clients > 0 and 'WPA' in encryption:
            return "Handshake Capture"
        
        # WPA3 downgrade
        if 'WPA3' in encryption:
            return "WPA3 Downgrade Attack"
        
        # WEP (legacy)
        if 'WEP' in encryption:
            return "WEP Crack"
        
        # Open network
        if encryption == 'Open':
            return "No Attack Needed (Open Network)"
        
        # Fallback
        return "Evil Twin Attack"
    
    def get_attack_description(self, attack_method):
        """Get description of the attack method."""
        descriptions = {
            "WPS Pixie Dust": "Exploits weak WPS implementation. Instant cracking (seconds).",
            "PMKID Attack": "Captures PMKID from router without clients. Fast offline cracking.",
            "Handshake Capture": "Deauthenticates clients to capture 4-way handshake. GPU cracking.",
            "WPA3 Downgrade Attack": "Forces WPA3 to fallback to WPA2, then uses standard attacks.",
            "WEP Crack": "Captures IVs and cracks WEP key (legacy encryption).",
            "Evil Twin Attack": "Creates fake AP with captive portal to capture password.",
            "No Attack Needed (Open Network)": "Network has no encryption."
        }
        return descriptions.get(attack_method, "Unknown attack method")
