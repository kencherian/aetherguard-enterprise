import ipaddress

class BitwiseValidator:
    """Provides deterministic validation for safety-critical networking parameters."""
    
    # Immutable Enterprise Infrastructure Core Safeguards
    # These segments represent mission-critical internal resources that must NEVER be quarantined
    PROTECTED_NETWORKS = [
        ipaddress.ip_network("10.0.0.0/24"),    # Core Financial Ledger Node Clusters
        ipaddress.ip_network("192.168.1.0/24")  # Identity/IAM Systems Management Enclave
    ]

    @staticmethod
    def validate_quarantine_subnet(target_ip: str, subnet_mask: str) -> bool:
        """
        Validates whether a proposed isolation target conflicts with core networks.
        Returns True if safe to apply isolation rules; False if a conflict is flagged.
        """
        try:
            target_addr = ipaddress.ip_address(target_ip)
            proposed_network = ipaddress.ip_network(f"{target_ip}/{subnet_mask}", strict=False)
            
            # 1. Check if the target IP itself resides inside any high-security zones
            for protected in BitwiseValidator.PROTECTED_NETWORKS:
                if target_addr in protected:
                    return False  # Safety Interlock Triggered: Deny Isolation Command Execution
                    
            # 2. Check if the calculated isolation subnet overlaps with protected network spaces
            for protected in BitwiseValidator.PROTECTED_NETWORKS:
                if proposed_network.overlaps(protected):
                    return False  # Safety Interlock Triggered: Overlap detected
            
            return True  # Target isolated safely from enterprise infrastructure cores
        except ValueError:
            return False  # Invalid networking syntax parameters: Deny Execution safely