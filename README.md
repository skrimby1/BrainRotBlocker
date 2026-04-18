# BrainrotBlocker

A high-friction, self-sabotage-proof interactive website blocker for Linux.

BrainrotBlocker modifies your `/etc/hosts` file and leverages Linux file immutability (`chattr +i`) to prevent you from easily disabling it. It includes an interactive Terminal User Interface (TUI) and a built-in 24-hour friction timer for unblocking requests.

## Features

- **Interactive TUI**: Easy-to-use menu for blocking, unblocking, and checking status.
- **File Immutability**: Uses `chattr +i` to lock `/etc/hosts`, making it read-only even for the root user.
- **Friction Engine**: Built-in 24-hour wait timer. When you request to unblock a site, you must wait exactly 24 hours before it is actually unblocked.
- **Auto-Configuration**: Automatically detects your home directory and stores state locally.

## Prerequisites

- Linux operating system
- Python 3.x
- Root privileges (via `sudo`)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/BrainRotBlocker.git
   cd BrainRotBlocker
   ```
2. Make the script executable:
   ```bash
   chmod +x brainrot.py
   ```

## Usage

You must run the script with `sudo` to allow it to modify and lock `/etc/hosts`:

```bash
sudo ./brainrot.py
```

### Menu Options
1. **Block a site**: Enter the domain you want to block (e.g., `twitter.com`). It will be blocked instantly.
2. **Request Unblock**: Enter a blocked domain. This initiates a 24-hour countdown. You must run this again after 24 hours to finalize the unblock.
3. **Status**: View all currently blocked sites and their unblock timer status.
4. **Quit**: Exit the application.

## How It Works

- The script temporarily removes the immutable flag (`chattr -i`) from `/etc/hosts`.
- It appends or removes the target domain routing it to `127.0.0.1`.
- It immediately reapplies the immutable flag (`chattr +i`) to `/etc/hosts`.
- State and timers are tracked in `~/.config/brainrot/state.json` (under the actual user's home directory, not `/root`).

## Warning

This tool is designed to be hard to bypass. Do not block sites you absolutely need for work or emergencies, as you will be forced to wait 24 hours to unblock them using the tool.

## License

MIT License. See `LICENSE` for details.
