# BrainrotBlocker Development Plan (v2 - Interactive Edition)

A guide to building a high-friction, "self-sabotage-proof" interactive website blocker for Linux.

## 1. Core Architecture
The blocker modifies `/etc/hosts` and uses Linux file immutability, but is now driven by an interactive TUI (Terminal User Interface).

### Key Components:
- **The Setup Engine:** Uses `pathlib` to auto-detect the user's home directory and initialize config folders (`~/.config/brainrot`).
- **Privilege Manager:** Automatically detects if the script has root access and prompts the user to use `sudo` if not.
- **The Interactive Menu:** A continuous loop that prompts the user for inputs rather than relying on CLI arguments.
- **The State Manager:** A JSON file storing the list of blocked domains and tracking the 24-hour unblock cooldown timers.
- **The Core Lock:** `chattr +i /etc/hosts` prevents modifications even from root.

---

## 2. Phase 1: Auto-Configuration & Setup
Make the app "smart" so the user doesn't have to create folders manually.

- Use `os.geteuid() == 0` to ensure the app is running as root.
- Use `os.environ.get('SUDO_USER')` to find the actual user's home directory (since running as sudo changes `~` to `/root`).
- Create `~/.config/brainrot/state.json` if it doesn't exist.

---

## 3. Phase 2: The Interactive TUI
Build a while-loop that presents options to the user.

- **Menu Options:** 1. Block a site.
  2. Request Unblock (Triggers wait timer).
  3. Status (View active blocks and timers).
  4. Quit.
- Ensure the user inputs are sanitized (`strip().lower()`).

---

## 4. Phase 3: The Locking Engine
When the user chooses to block a site:

- Script removes `chattr +i` (if active).
- Script adds `127.0.0.1 targetsite.com` to `/etc/hosts`.
- Script immediately reapplies `sudo chattr +i /etc/hosts`.

---

## 5. Phase 4: The Friction Engine (Timer)
When the user asks to unblock:

- The script checks `state.json`. If an unblock is not pending, it logs the current Unix timestamp and tells the user to wait 24 hours.
- If an unblock *is* pending, it compares the stored timestamp with the current time. 
- If `current_time > request_time + 86400`, the script removes the block and updates the JSON.

---

## 6. Phase 5: Anti-Tamper Systemd Daemon (Future Extension)
- Create a `brainrot.service` that runs a check every 60 seconds.
- If `/etc/hosts` is modified manually, the daemon overwrites it with the locked version and resets the `chattr +i` flag.
