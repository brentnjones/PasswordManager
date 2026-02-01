"""
Secure Password Manager - MLS2 Assignment
A command-line password manager implementing authentication, encryption, and secure data handling.
"""

import os
import json
import hashlib
import getpass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from datetime import datetime
import base64


class PasswordManager:
    """A secure password manager with encryption and authentication."""
    
    def __init__(self, master_password_file="master_password.txt", 
                 passwords_file="passwords_encrypted.json"):
        """
        Initialize the password manager.
        
        Args:
            master_password_file: File to store hashed master password
            passwords_file: File to store encrypted passwords
        """
        self.master_password_file = master_password_file
        self.passwords_file = passwords_file
        self.cipher = None
        self.authenticated = False
        
    def hash_password(self, password, salt=None):
        """
        Hash a password using PBKDF2HMAC.
        
        Args:
            password: Password to hash
            salt: Salt for hashing (generated if not provided)
            
        Returns:
            Tuple of (hashed_password, salt) as base64 strings
        """
        if salt is None:
            salt = os.urandom(16)
        else:
            salt = base64.b64decode(salt)
            
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = kdf.derive(password.encode())
        return base64.b64encode(key).decode(), base64.b64encode(salt).decode()
    
    def setup_master_password(self):
        """Set up the master password for first-time use."""
        print("\n=== Initial Setup ===")
        while True:
            password = getpass.getpass("Create a master password: ")
            confirm = getpass.getpass("Confirm master password: ")
            
            if password == confirm and len(password) >= 8:
                hashed, salt = self.hash_password(password)
                with open(self.master_password_file, 'w') as f:
                    json.dump({'hash': hashed, 'salt': salt}, f)
                print("✓ Master password set successfully!")
                return True
            elif len(password) < 8:
                print("✗ Password must be at least 8 characters long.")
            else:
                print("✗ Passwords do not match. Try again.")
    
    def authenticate(self):
        """Authenticate user with master password."""
        if not os.path.exists(self.master_password_file):
            self.setup_master_password()
            self.authenticated = True
            self._initialize_encryption()
            return True
            
        for attempt in range(3):
            password = getpass.getpass(f"Enter master password (Attempt {attempt + 1}/3): ")
            
            with open(self.master_password_file, 'r') as f:
                stored = json.load(f)
            
            hashed, _ = self.hash_password(password, stored['salt'])
            
            if hashed == stored['hash']:
                print("✓ Authentication successful!")
                self.authenticated = True
                self._initialize_encryption(password)
                return True
            else:
                print("✗ Invalid password.")
        
        print("\n✗ Authentication failed. Maximum attempts exceeded.")
        return False
    
    def _initialize_encryption(self, master_password=""):
        """Initialize the encryption cipher."""
        if not master_password:
            master_password = getpass.getpass("Enter master password for encryption: ")
        
        # Derive encryption key from master password
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'password_manager_salt_v1',
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(
            kdf.derive(master_password.encode())
        )
        self.cipher = Fernet(key)
    
    def add_password(self, service, username, password=None):
        """
        Add a new password to the manager.
        
        Args:
            service: Name of the service/website
            username: Username for the service
            password: Password (prompted if not provided)
        """
        if not self.authenticated:
            print("✗ Not authenticated.")
            return False
        
        if password is None:
            password = getpass.getpass(f"Enter password for {service}: ")
        
        passwords = self._load_passwords()
        
        if service in passwords:
            overwrite = input(f"Service '{service}' already exists. Overwrite? (y/n): ")
            if overwrite.lower() != 'y':
                return False
        
        encrypted_password = self.cipher.encrypt(password.encode()).decode()
        
        passwords[service] = {
            'username': username,
            'password': encrypted_password,
            'created': datetime.now().isoformat(),
            'last_modified': datetime.now().isoformat()
        }
        
        self._save_passwords(passwords)
        print(f"✓ Password for '{service}' saved successfully!")
        return True
    
    def retrieve_password(self, service):
        """
        Retrieve a password for a service.
        
        Args:
            service: Name of the service
            
        Returns:
            Dictionary with username and password, or None if not found
        """
        if not self.authenticated:
            print("✗ Not authenticated.")
            return None
        
        passwords = self._load_passwords()
        
        if service not in passwords:
            print(f"✗ Service '{service}' not found.")
            return None
        
        entry = passwords[service]
        decrypted_password = self.cipher.decrypt(
            entry['password'].encode()
        ).decode()
        
        return {
            'service': service,
            'username': entry['username'],
            'password': decrypted_password,
            'created': entry['created'],
            'last_modified': entry['last_modified']
        }
    
    def list_services(self):
        """List all stored services."""
        if not self.authenticated:
            print("✗ Not authenticated.")
            return []
        
        passwords = self._load_passwords()
        
        if not passwords:
            print("No passwords stored yet.")
            return []
        
        print("\n=== Stored Services ===")
        for i, service in enumerate(passwords.keys(), 1):
            username = passwords[service]['username']
            print(f"{i}. {service} (User: {username})")
        
        return list(passwords.keys())
    
    def delete_password(self, service):
        """Delete a password entry."""
        if not self.authenticated:
            print("✗ Not authenticated.")
            return False
        
        passwords = self._load_passwords()
        
        if service not in passwords:
            print(f"✗ Service '{service}' not found.")
            return False
        
        confirm = input(f"Delete password for '{service}'? (y/n): ")
        if confirm.lower() == 'y':
            del passwords[service]
            self._save_passwords(passwords)
            print(f"✓ Password for '{service}' deleted!")
            return True
        
        return False
    
    def update_password(self, service, password=None):
        """Update a password entry."""
        if not self.authenticated:
            print("✗ Not authenticated.")
            return False
        
        passwords = self._load_passwords()
        
        if service not in passwords:
            print(f"✗ Service '{service}' not found.")
            return False
        
        if password is None:
            password = getpass.getpass(f"Enter new password for {service}: ")
        
        encrypted_password = self.cipher.encrypt(password.encode()).decode()
        passwords[service]['password'] = encrypted_password
        passwords[service]['last_modified'] = datetime.now().isoformat()
        
        self._save_passwords(passwords)
        print(f"✓ Password for '{service}' updated successfully!")
        return True
    
    def search_service(self, keyword):
        """Search for services by keyword."""
        if not self.authenticated:
            print("✗ Not authenticated.")
            return []
        
        passwords = self._load_passwords()
        results = [service for service in passwords.keys() 
                   if keyword.lower() in service.lower()]
        
        if not results:
            print(f"No services found matching '{keyword}'.")
            return []
        
        print(f"\n=== Search Results for '{keyword}' ===")
        for i, service in enumerate(results, 1):
            username = passwords[service]['username']
            print(f"{i}. {service} (User: {username})")
        
        return results
    
    def view_password_details(self, service):
        """View detailed information about a stored password."""
        if not self.authenticated:
            print("✗ Not authenticated.")
            return None
        
        entry = self.retrieve_password(service)
        if entry:
            print(f"\n=== Password Details ===")
            print(f"Service: {entry['service']}")
            print(f"Username: {entry['username']}")
            print(f"Password: {'*' * len(entry['password'])}")
            print(f"Created: {entry['created']}")
            print(f"Last Modified: {entry['last_modified']}")
        return entry
    
    def _load_passwords(self):
        """Load encrypted passwords from file."""
        if not os.path.exists(self.passwords_file):
            return {}
        
        with open(self.passwords_file, 'r') as f:
            return json.load(f)
    
    def _save_passwords(self, passwords):
        """Save passwords to encrypted file."""
        with open(self.passwords_file, 'w') as f:
            json.dump(passwords, f, indent=2)


def main():
    """Main application loop."""
    manager = PasswordManager()
    
    print("\n" + "="*60)
    print("     SECURE PASSWORD MANAGER v1.0")
    print("  Industry-Grade Security with Encryption")
    print("="*60)
    
    # Authenticate
    if not manager.authenticate():
        print("Exiting...")
        return
    
    while True:
        print("\n" + "="*60)
        print("                    MAIN MENU")
        print("="*60)
        print("1. Add new password")
        print("2. Retrieve password")
        print("3. List all services")
        print("4. Update password")
        print("5. Delete password")
        print("6. Search services")
        print("7. View password details")
        print("8. Exit")
        print("="*60)
        
        choice = input("\nSelect an option (1-8): ").strip()
        
        if choice == '1':
            print("\n--- Add New Password ---")
            service = input("Service name: ").strip()
            username = input("Username: ").strip()
            password = getpass.getpass("Password (press Enter to type manually): ")
            manager.add_password(service, username, password if password else None)
            
        elif choice == '2':
            print("\n--- Retrieve Password ---")
            service = input("Service name: ").strip()
            entry = manager.retrieve_password(service)
            if entry:
                print(f"\n✓ Found!")
                print(f"  Service: {entry['service']}")
                print(f"  Username: {entry['username']}")
                print(f"  Password: {entry['password']}")
                print(f"  Created: {entry['created']}")
                print(f"  Last Modified: {entry['last_modified']}")
            
        elif choice == '3':
            manager.list_services()
            
        elif choice == '4':
            print("\n--- Update Password ---")
            service = input("Service name: ").strip()
            manager.update_password(service)
            
        elif choice == '5':
            print("\n--- Delete Password ---")
            service = input("Service name: ").strip()
            manager.delete_password(service)
            
        elif choice == '6':
            print("\n--- Search Services ---")
            keyword = input("Search keyword: ").strip()
            manager.search_service(keyword)
            
        elif choice == '7':
            print("\n--- View Password Details ---")
            service = input("Service name: ").strip()
            manager.view_password_details(service)
            
        elif choice == '8':
            print("\n✓ Goodbye! Your passwords are securely stored.")
            break
        
        else:
            print("✗ Invalid option. Please try again.")


if __name__ == "__main__":
    main()
