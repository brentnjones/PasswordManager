# Secure Password Manager - User Guide

## Overview
The Secure Password Manager (pwdmgr) is a command-line tool that allows you to securely store, retrieve, update, and manage passwords for multiple services. All passwords are encrypted using industry-standard cryptography.

## Getting Started

### Launching the Program
```bash
pwdmgr
```

Or with full path:
```bash
/home/brentjon/projects/JHU/.venv/bin/python /home/brentjon/projects/JHU/secure_password_manager.py
```

### Initial Setup
On first launch, you'll be prompted to create a **master password**:
- This password is used to authenticate and decrypt your password vault
- **Minimum 8 characters required**
- Choose a strong, unique password
- You'll be prompted to confirm it

Example:
```
Create a master password: ••••••••••••••••
Confirm master password: ••••••••••••••••
✓ Master password set successfully!
```

### Authentication
On subsequent launches, enter your master password:
```
Enter master password (Attempt 1/3): ••••••••••••••••
✓ Authentication successful!
```

**Note:** You have 3 attempts. After 3 failed attempts, the program exits.

---

## Main Menu Options

After authentication, you'll see the main menu with 8 options:

```
============================================================
                    MAIN MENU
============================================================
1. Add new password
2. Retrieve password
3. List all services
4. Update password
5. Delete password
6. Search services
7. View password details
8. Exit
============================================================
```

---

## Features & Usage

### 1. Add New Password
**Option: 1**

Store a new password for a service/website.

```
Service name: Gmail
Username: john@gmail.com
Password (press Enter to type manually): ••••••••••
✓ Password for 'Gmail' saved successfully!
```

**Input Details:**
- **Service name:** The name of the service (e.g., Gmail, GitHub, Amazon)
- **Username:** Your username/email for that service
- **Password:** Your password (input is hidden for security)

**What happens:**
- Password is encrypted using Fernet encryption
- Stored in `passwords_encrypted.json`
- Metadata includes creation date and last modified timestamp

---

### 2. Retrieve Password
**Option: 2**

Decrypt and display a stored password.

```
Service name: Gmail
✓ Found!
  Service: Gmail
  Username: john@gmail.com
  Password: MySecurePassword123
  Created: 2026-02-01T10:15:30.123456
  Last Modified: 2026-02-01T10:15:30.123456
```

**Input Details:**
- **Service name:** Exact name of the service to retrieve

---

### 3. List All Services
**Option: 3**

View all stored services and their usernames.

```
=== Stored Services ===
1. Gmail (User: john@gmail.com)
2. GitHub (User: jdoe)
3. AWS (User: admin@company.com)
```

---

### 4. Update Password
**Option: 4**

Modify an existing password.

```
Service name: Gmail
Enter new password for Gmail: ••••••••••••••••
✓ Password for 'Gmail' updated successfully!
```

**What happens:**
- Old password is replaced with the new one
- "Last Modified" timestamp is updated
- All other metadata remains the same

---

### 5. Delete Password
**Option: 5**

Permanently remove a stored password entry.

```
Service name: Gmail
Delete password for 'Gmail'? (y/n): y
✓ Password for 'Gmail' deleted!
```

**Warning:** This action is permanent and cannot be undone.

---

### 6. Search Services
**Option: 6**

Find services by keyword.

```
Search keyword: git
=== Search Results for 'git' ===
1. GitHub (User: jdoe)
2. GitLab (User: jdoe@company.com)
```

---

### 7. View Password Details
**Option: 7**

Display detailed information about a stored password without showing the actual password.

```
Service name: Gmail
=== Password Details ===
Service: Gmail
Username: john@gmail.com
Password: ••••••••••
Created: 2026-02-01T10:15:30.123456
Last Modified: 2026-02-01T10:15:30.123456
```

---

### 8. Exit
**Option: 8**

Securely exit the program.

```
✓ Goodbye! Your passwords are securely stored.
```

---

## Files Created

The password manager creates two files in the project directory:

### 1. `master_password.txt`
- Contains the **hashed master password** and **salt**
- **NOT** your actual password (hashed with PBKDF2)
- Never stored in plain text
- Format: JSON with `hash` and `salt` fields

### 2. `passwords_encrypted.json`
- Contains all encrypted passwords
- **NOT** readable without decryption
- Stored in JSON format for easy portability
- Example structure:
```json
{
  "Gmail": {
    "username": "john@gmail.com",
    "password": "gAAAAABnvU8XcEj...encrypted...",
    "created": "2026-02-01T10:15:30.123456",
    "last_modified": "2026-02-01T10:15:30.123456"
  }
}
```

---

## Security Best Practices

1. **Master Password:** Choose a strong, unique password (12+ characters with mix of upper/lower/numbers/symbols)
2. **Keep Vault Private:** Don't share `passwords_encrypted.json` or `master_password.txt`
3. **Regular Updates:** Update passwords regularly for sensitive accounts
4. **Backup:** Keep backups of your vault in a secure location
5. **Unique Passwords:** Use unique passwords for each service
6. **Never Share:** Don't share your master password with anyone

---

## Troubleshooting

### "Command not found: pwdmgr"
Make sure the alias is set in `~/.bashrc`:
```bash
alias pwdmgr='/home/brentjon/projects/JHU/.venv/bin/python /home/brentjon/projects/JHU/secure_password_manager.py'
```

### "Service not found"
- Service names are case-sensitive
- Make sure you enter the exact name

### "Password must be at least 8 characters"
- Master password requires minimum 8 characters
- Try a longer password

### "Authentication failed. Maximum attempts exceeded"
- You entered the wrong password 3 times
- Restart the program and try again

---

## Tips & Tricks

- **Search before adding:** Use option 6 to search if a service already exists
- **Bulk operations:** You can manage multiple services in one session
- **Password strength:** Use complex passwords with uppercase, lowercase, numbers, and symbols
- **Session security:** Your decrypted passwords are only in memory during this session

---

## Support

For issues or questions:
1. Check that the virtual environment is activated
2. Ensure cryptography package is installed
3. Verify file permissions for `passwords_encrypted.json`
