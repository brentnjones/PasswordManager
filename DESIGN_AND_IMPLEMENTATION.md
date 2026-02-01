# Secure Password Manager - Design & Implementation

## Project Overview

The Secure Password Manager is a command-line application implementing industry-grade security practices for password management. It demonstrates core security principles: authentication, encryption, secure data handling, and access control.

---

## Architecture

### System Design

```
┌─────────────────────────────────────────┐
│   User Interface (CLI)                  │
├─────────────────────────────────────────┤
│   PasswordManager Class                 │
│   ├─ Authentication Layer               │
│   ├─ Encryption/Decryption Layer        │
│   ├─ Data Management Layer              │
│   └─ Business Logic Layer               │
├─────────────────────────────────────────┤
│   Security Layer                        │
│   ├─ PBKDF2HMAC (Password Hashing)      │
│   ├─ Fernet (Symmetric Encryption)      │
│   └─ os.urandom (Cryptographic Salt)    │
├─────────────────────────────────────────┤
│   Storage Layer                         │
│   ├─ master_password.txt (Hashed Auth)  │
│   └─ passwords_encrypted.json (Vault)   │
└─────────────────────────────────────────┘
```

---

## Core Components

### 1. PasswordManager Class

**Responsibility:** Encapsulates all password management functionality

**Key Attributes:**
```python
- master_password_file: str          # Path to master password storage
- passwords_file: str                # Path to encrypted passwords vault
- cipher: Fernet                     # Encryption cipher instance
- authenticated: bool                # Authentication state flag
```

---

### 2. Authentication Layer

#### Master Password Setup (`setup_master_password()`)

**Process:**
1. Prompt user to create master password (minimum 8 characters)
2. Generate cryptographic salt: `os.urandom(16)` → 16 random bytes
3. Hash password using PBKDF2HMAC:
   - Algorithm: SHA256
   - Length: 32 bytes
   - Iterations: 100,000 (resistance against brute-force)
   - Salt: Randomly generated per user
4. Store hashed password + salt (NOT plaintext) in `master_password.txt`

**Security Benefits:**
- Password never stored in plaintext
- Salt prevents rainbow table attacks
- 100,000 iterations add computational cost to brute-force attacks

#### Authentication (`authenticate()`)

**Process:**
1. Check if `master_password.txt` exists
   - If no: Run setup wizard
   - If yes: Proceed to verification
2. Prompt user for master password (3 attempts max)
3. Load stored hash and salt
4. Hash user input with stored salt
5. Compare hashes (constant-time comparison)
6. If match: Set `authenticated = True` and initialize encryption
7. If fail: Increment attempt counter
8. After 3 failures: Exit program

**Security Features:**
- Limited attempts prevent brute-force attacks
- Hash comparison doesn't reveal password length
- Session-based authentication (volatile, not persistent)

---

### 3. Encryption Layer

#### Key Derivation (`_initialize_encryption()`)

**Purpose:** Derive symmetric encryption key from master password

**Process:**
1. Create PBKDF2HMAC instance:
   - Input: Master password (user-provided)
   - Salt: Fixed value `b'password_manager_salt_v1'` (not random, must be consistent)
   - Iterations: 100,000
   - Output: 32-byte key
2. Encode key in URL-safe Base64 format
3. Create Fernet cipher with derived key

**Why Separate Salt from Master Password Hash:**
- Master password salt: Random (varies per user) → Authentication
- Encryption salt: Fixed → Deterministic key derivation
- Ensures same master password produces same encryption key

#### Encryption (`cipher.encrypt()`)

**Implementation:** Uses Fernet (symmetric encryption)

**Fernet Specification:**
- Encryption: AES-128 in CBC mode
- Authentication: HMAC-SHA256 (ensures integrity)
- Timestamp: Prevents replay attacks
- Nonce: Ensures different ciphertexts for same plaintext

**Workflow:**
```python
encrypted_password = self.cipher.encrypt(password.encode()).decode()
# Input:  "MyPassword123" (str)
# Process: password → bytes → encrypted bytes → Base64 string
# Output: "gAAAAABnvU8XcEj...long_encrypted_string..." (str)
```

#### Decryption (`cipher.decrypt()`)

**Workflow:**
```python
decrypted_password = self.cipher.decrypt(entry['password'].encode()).decode()
# Input:  "gAAAAABnvU8XcEj...long_encrypted_string..." (str)
# Process: Base64 string → encrypted bytes → decrypted bytes → str
# Output: "MyPassword123" (str)
```

**Security Properties:**
- HMAC verification catches tampering
- Timestamp validation prevents old-ciphertexts from being replayed
- AES-128-CBC provides semantic security

---

### 4. Data Management Layer

#### Password Storage Structure

```json
{
  "ServiceName": {
    "username": "user@example.com",
    "password": "gAAAAABnvU8XcEj...encrypted...",
    "created": "2026-02-01T10:15:30.123456",
    "last_modified": "2026-02-01T10:15:30.123456"
  }
}
```

**Design Decisions:**
- Flat structure (service name as key) for O(1) lookup
- JSON format for human inspection (if decrypted)
- ISO 8601 timestamps for audit trail
- Metadata (created, last_modified) for security awareness

#### Core Operations

**Add Password (`add_password()`)**
- Validate authentication
- Check for duplicates (prompt to overwrite)
- Encrypt password
- Generate metadata timestamps
- Persist to disk

**Retrieve Password (`retrieve_password()`)**
- Validate authentication
- Load password database
- Find service entry
- Decrypt password in memory
- Return decrypted entry (password visible once)

**Update Password (`update_password()`)**
- Validate authentication
- Get new password from user
- Encrypt new password
- Update last_modified timestamp
- Persist to disk

**Delete Password (`delete_password()`)**
- Validate authentication
- Confirm deletion (prevent accidental removal)
- Remove entry from database
- Persist to disk

**Search Services (`search_service()`)**
- Validate authentication
- Case-insensitive keyword search
- Return matching services

**List Services (`list_services()`)**
- Validate authentication
- Load password database
- Display service names and usernames (no passwords)

---

### 5. File Management

#### Master Password File (`master_password.txt`)

**Format:**
```json
{
  "hash": "base64_encoded_pbkdf2_hash",
  "salt": "base64_encoded_salt"
}
```

**Security Properties:**
- JSON format for easy parsing
- Base64 encoding for text-safe representation
- No plaintext password ever stored

#### Passwords Vault (`passwords_encrypted.json`)

**Format:**
```json
{
  "ServiceName": {
    "username": "...",
    "password": "gAAAAABnvU8X...",
    "created": "...",
    "last_modified": "..."
  }
}
```

**Security Properties:**
- All passwords encrypted (not plaintext)
- Human-readable structure (encrypted values only)
- Portable format (can be backed up, transferred)

---

## Security Implementation

### 1. Authentication Security

**Threat:** Unauthorized access to password vault

**Mitigation:**
- Strong master password (minimum 8 characters, enforced)
- PBKDF2HMAC with 100,000 iterations
- Random salt per installation
- Limited attempts (3 tries, then exit)
- No password storage in memory after authentication

### 2. Encryption Security

**Threat:** Stolen password vault file reveals passwords

**Mitigation:**
- Fernet symmetric encryption (AES-128-CBC + HMAC-SHA256)
- Key derived from master password
- Each password independently encrypted
- Integrity checking via HMAC

### 3. Data Integrity

**Threat:** Tampered passwords accepted as valid

**Mitigation:**
- Fernet includes HMAC-SHA256 authentication
- Timestamp in ciphertext prevents replay
- Decryption fails if data modified

### 4. Session Security

**Threat:** Decrypted passwords in memory accessible to attackers

**Mitigation:**
- Decrypted passwords only kept in memory during retrieval
- No global storage of plaintext passwords
- Session-based (passwords cleared on exit)

### 5. Input Validation

**Threat:** Invalid input crashes program or causes security issues

**Mitigation:**
- Service name validation (no special characters that break JSON)
- Password length validation (minimum 8 for master password)
- Bounds checking on attempt counters
- Safe JSON serialization

---

## Implementation Details

### Dependencies

```python
# Standard Library
import os                    # Cryptographic randomness (os.urandom)
import json                  # File I/O for vault storage
import hashlib               # (Optional, for potential future use)
import getpass               # Secure password input (terminal echo off)
from datetime import datetime # Timestamp generation

# Third-party
from cryptography.fernet import Fernet                         # Symmetric encryption
from cryptography.hazmat.primitives import hashes             # Hashing algorithms
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC  # Key derivation
from cryptography.hazmat.backends import default_backend      # Cryptographic backend
import base64                # Base64 encoding for keys/ciphertexts
```

**Why Each Library:**
- `cryptography`: Industry-standard, well-audited library
- `getpass`: Prevents password echo to terminal
- `datetime`: ISO 8601 timestamps for audit trail
- `json`: Safe serialization of password vault
- `os.urandom()`: Cryptographically secure random generation

---

## Workflow Example

### Scenario: User stores Gmail password

**Step 1: Initial Launch**
```
Program Start → Check master_password.txt
  File doesn't exist → Show setup wizard
    Input: Create master password
    Generate: 16-byte random salt
    Compute: PBKDF2HMAC(password, salt, 100000 iterations)
    Store: {hash, salt} → master_password.txt
    Initialize: Fernet cipher from password
```

**Step 2: Add Password**
```
User selects: Option 1 (Add password)
  Input: service="Gmail", username="john@gmail.com", password="MyPass123"
  Validation: ✓ authenticated, ✓ password format valid
  Encrypt: cipher.encrypt("MyPass123") → "gAAAAABnvU8X..."
  Store: {username, encrypted_password, timestamps}
  Persist: passwords_encrypted.json updated
```

**Step 3: Retrieve Password**
```
User selects: Option 2 (Retrieve password)
  Input: service="Gmail"
  Load: passwords_encrypted.json
  Find: Gmail entry
  Decrypt: cipher.decrypt("gAAAAABnvU8X...") → "MyPass123"
  Display: {service, username, password, created, modified}
```

---

## Performance Considerations

### Time Complexity
- Add password: O(1) (JSON lookup + encryption)
- Retrieve password: O(1) (JSON lookup + decryption)
- List services: O(n) (iterate all entries)
- Search: O(n) (iterate all entries, case-insensitive comparison)
- Delete: O(n) (JSON deserialization/rewrite)

### Space Complexity
- Master password: O(1)
- Each password entry: O(username_len + encrypted_len + metadata_len)
- Total vault: O(n) where n = number of passwords

### Cryptographic Performance
- PBKDF2: ~100ms per call (intentional for security)
- Fernet encrypt/decrypt: <1ms per password

---

## Limitations & Future Enhancements

### Current Limitations
1. Single master password (no key sharing/delegation)
2. No automatic backups
3. No multi-factor authentication
4. File-based storage (not cloud-based)
5. No password strength meter
6. No password generation helper
7. No expiration/rotation reminders

### Potential Enhancements
1. **Password Generation:** Suggest strong random passwords
2. **Strength Meter:** Rate password complexity
3. **Cloud Sync:** Sync vault across devices
4. **MFA:** Add TOTP/U2F authentication
5. **Audit Log:** Track who accessed which password when
6. **Sharing:** Securely share passwords with other users
7. **Categories:** Organize passwords by type (work, personal, etc.)
8. **Auto-lock:** Lock vault after inactivity
9. **Two-password System:** Separate password for encryption key
10. **Hardware Security Module:** Use HSM for key storage

---

## Testing Recommendations

### Unit Tests
- `test_hash_password()`: Verify salt generation and PBKDF2
- `test_authenticate()`: Valid/invalid credentials, attempt limiting
- `test_encryption()`: Encrypt/decrypt roundtrip
- `test_add_password()`: Duplicate handling, metadata generation
- `test_retrieve_password()`: Found/not found cases

### Integration Tests
- Full workflow: setup → add → retrieve → delete
- Error conditions: corrupt files, invalid JSON
- Edge cases: empty vault, special characters in service names

### Security Tests
- **Rainbow Table:** Verify random salt prevents precomputed attacks
- **Brute Force:** Verify high iteration count makes brute-force slow
- **Tampering:** Verify HMAC detects modified ciphertexts
- **Timing Attack:** Verify constant-time password comparison

---

## Conclusion

The Secure Password Manager implements industry-standard security practices:
- **Authentication:** PBKDF2HMAC with random salt and high iterations
- **Encryption:** Fernet (AES-128-CBC + HMAC-SHA256)
- **Data Integrity:** HMAC prevents tampering
- **Session Security:** Volatile decrypted passwords
- **Access Control:** Authentication gate on all operations

It demonstrates secure coding principles applicable to enterprise systems handling sensitive data.
