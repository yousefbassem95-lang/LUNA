"""Logging utility for LUNA."""

import os
import json
from datetime import datetime

class Logger:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        self.session_file = os.path.join(
            log_dir,
            f"luna_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
    
    def log(self, message, level="INFO"):
        """Log a message to file."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        with open(self.session_file, 'a') as f:
            f.write(log_entry)
    
    def log_attack(self, target, attack_method, result):
        """Log attack attempt and result."""
        log_data = {
            'timestamp': datetime.now().isoformat(),
            'target': target,
            'attack_method': attack_method,
            'result': result
        }
        
        self.log(json.dumps(log_data), level="ATTACK")
    
    def log_success(self, ssid, password, method, duration):
        """Log successful password recovery."""
        result_file = os.path.join(
            self.log_dir,
            f"{ssid.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.txt"
        )
        
        with open(result_file, 'w') as f:
            f.write(f"SSID: {ssid}\n")
            f.write(f"Password: {password}\n")
            f.write(f"Method: {method}\n")
            f.write(f"Duration: {duration} seconds\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
        
        self.log(f"Password found for {ssid}: {password}", level="SUCCESS")
        
        return result_file
    
    def export_json(self, results):
        """Export results to JSON format."""
        import json
        json_file = os.path.join(self.log_dir, "luna_results.json")
        
        with open(json_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        return json_file
    
    def export_csv(self, results):
        """Export results to CSV format."""
        import csv
        csv_file = os.path.join(self.log_dir, "luna_results.csv")
        
        with open(csv_file, 'w', newline='') as f:
            if isinstance(results, list) and results:
                writer = csv.DictWriter(f, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
            elif isinstance(results, dict):
                writer = csv.DictWriter(f, fieldnames=results.keys())
                writer.writeheader()
                writer.writerow(results)
        
        return csv_file
