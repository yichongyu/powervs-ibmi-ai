# Access remote server via jump server from Windows

## Table of Contents

- [Check if OpenSSH is installed on Windows](#check-if-openssh-is-installed-on-windows)
- [Gather information](#gather-information)
- [Connect to remote server via jump server from Windows](#connect-to-remote-server-via-jump-server-from-windows)
  - [Connect via settings in config file](#connect-via-settings-in-config-file)
  - [Find or create config file](#find-or-create-config-file)
  - [Update config file](#update-config-file)
  - [Update permission of SSH private key file](#update-permission-of-ssh-private-key-file)
  - [Connect to the remote server](#connect-to-the-remote-server)
- [Appendix: PuTTY Method (NOT VALIDATED)](#appendix-putty-method-not-validated)

## Check if OpenSSH is installed on Windows

1. Run in PowerShell:

```powershell
Get-Command ssh
```

2. If it's not found, install it via:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Client
```

## Gather information

Gather the following information needed for the connection:

| Name | Sample value | Description |
|------|--------------|-------------|
| access_host_or_ip | 52.116.129.27 | Jump server IP |
| powervs_instance_management_ip | 10.51.0.151 | PowerVS private IP |
| PRIVATE_KEY_FILE | C:\Users\YourName\.ssh\tz-147-pvt-key.txt | Path to SSH private key file |

## Connect to remote server via jump server from Windows

You can either connect directly on command-line via SSH with options, or if you want to avoid typing a long command, you can add connection information to your config file. Here are instructions by adding information to config file and connect.

### Connect via settings in config file

If want to avoid typing in the command each time, you can add settings to SSH config.

### Find or create config file

1. For Windows with OpenSSH, the config file is typically located at:

```
C:\Users\YourName\.ssh\config
```

2. Create the folder if it does not exist.

```powershell
New-Item -ItemType Directory -Path "$HOME\.ssh" -Force
```

3. Use PowerShell to open it (create it if it doesn't exist):

> **Note:** Use quote to avoid saving the file with extension.

```powershell
notepad "$HOME\.ssh\config"
```

4. And when saving a new file, choose "Save as type" → All Files, and enter the filename as: `"config"` with quotes.

5. Check what files actually exist.

```powershell
Get-ChildItem "$HOME\.ssh"
```

Or specifically:

```powershell
Get-Item "$HOME\.ssh\config*"
```

6. If config.txt was accidentally created instead of config, you can remove it:

```powershell
Remove-Item "$HOME\.ssh\config.txt"
```

And then re-create the proper config file:

```powershell
notepad "$HOME\.ssh\config"
```

### Update config file

7. Add the following to the config file.

```
Host jump
    HostName REPLACE_WITH_JUMP_SERVER_IP
    User root
    IdentityFile REPLACE_WITH_PATH_TO_PRIVATE_KEY_FILE

Host my-server
    HostName REPLACE_WITH_POWERVS_PRIVATE_IP
    User root
    IdentityFile REPLACE_WITH_PATH_TO_PRIVATE_KEY_FILE
    ProxyJump jump
```

For example:

```
Host jump
    HostName 52.116.129.27
    User root
    IdentityFile C:\Users\YourName\.ssh\tz-147-pvt-key.txt

Host my-server
    HostName 10.51.0.151
    User root
    IdentityFile C:\Users\YourName\.ssh\tz-147-pvt-key.txt
    ProxyJump jump
```

### Update permission of SSH private key file

8. In PowerShell, set environment variable.

```powershell
$env:PRIVATE_KEY_FILE = "PATH_TO_YOUR_PRIVATE_KEY_FILE"
```

For example,

```powershell
$env:PRIVATE_KEY_FILE = "C:\Users\YourName\.ssh\tz-147-pvt-key.txt"
```

9. Set the correct permission, by removing inherited permissions first and granting only you the full control.

```powershell
icacls $env:PRIVATE_KEY_FILE /inheritance:r
icacls $env:PRIVATE_KEY_FILE /grant:r "$env:USERNAME:F"
```

10. Confirm permissions. You should see only your username with full control.

```powershell
icacls $env:PRIVATE_KEY_FILE
```

### Connect to the remote server

11. Now you can simply connect with the following command.

```bash
ssh my-server
```

---

## Appendix: PuTTY Method (NOT VALIDATED)

> **⚠️ WARNING: THESE INSTRUCTIONS HAVE NOT BEEN VALIDATED ⚠️**
>
> This section is provided for reference purposes only. The steps below have not been tested or verified. Use at your own risk.
>
> Port 22 needs to be open on both the jump server and target server.

To connect to a remote server via a jump server (bastion host) using PuTTY on Windows, follow these steps. PuTTY doesn't support the ssh -J (ProxyJump) option natively, but you can configure it using SSH tunneling (proxy chaining).

**Jump server (bastion):**
- Hostname: jump.example.com
- User: jumpuser
- Private key: jump.ppk

**Target server:**
- Hostname: target.internal
- User: targetuser
- Private key: target.ppk

### Convert your SSH private keys to .ppk format (if needed)

If your keys are in OpenSSH format (.pem or .key), convert them using PuTTYgen:

1. Open PuTTYgen
2. Click Load → select your .pem file (set filter to All Files if needed)
3. Click Save private key → save as jump.ppk or target.ppk

### Configure Jump Server in PuTTY

1. Open PuTTY
2. In the Session section:
   - Host Name: jump.example.com
   - Port: 22
   - Save this session as jump
3. In Connection > SSH > Auth:
   - Browse for the private key file: jump.ppk
4. Save the session:
   - Back to Session, enter jump as the name and click Save

### Configure Target Server with Jump Proxy

1. In PuTTY:
   - Host Name: target.internal
   - Save session as target-via-jump
2. Go to Connection > SSH > Proxy:
   - Proxy type: SSH
   - Proxy hostname: jump.example.com
   - Port: 22
   - Username: jumpuser
   - Check: "Do DNS name lookup at proxy end"
3. In Connection > SSH > Auth:
   - Load your target private key (target.ppk)
4. Save the session:
   - Back to Session, name it target-via-jump and click Save

### Connect!

Now double-click the target-via-jump session. PuTTY will:

1. Connect to jump.example.com as jumpuser
2. Then proxy the connection to target.internal as targetuser