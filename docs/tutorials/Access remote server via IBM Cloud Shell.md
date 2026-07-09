# Access remote server via IBM Cloud Shell

## Table of Contents

- [Gather information](#gather-information)
- [Connect to remote server](#connect-to-remote-server)
- [Sample scp command for file transfer](#sample-scp-command-for-file-transfer)

## Gather information

Gather the following information needed for the connection:

| Name | Sample value | Description |
|------|--------------|-------------|
| access_host_or_ip | 52.116.129.27 | Jump server IP |
| powervs_instance_management_ip | 10.51.0.151 | PowerVS private IP |
| PRIVATE_KEY_FILE | ~/.ssh/tz-147-pvt-key | Path to SSH private key file |

## Connect to remote server

1. Click **IBM Cloud Shell** (A) to open the shell.

![Open IBM Cloud Shell](../images/cloudshell/cloud-shell-open.png)

2. Click **upload file icon** (A) and select the private key file you would like to upload. In this example, the file name is `tz-147-pvt-key`.

> **Note:** Replace private key filename with your file name in the following commands.

![Upload private key](../images/cloudshell/cloud-shell-upload.png)

3. You should now see the file in your directory.

```bash
ls -l
```

Sample output:

![List files](../images/cloudshell/cloud-shell-ls.png)

4. Create `.ssh` folder if it does not exist.

```bash
mkdir .ssh
```

5. Move the key file to `.ssh` directory.

```bash
mv tz-147-pvt-key .ssh
```

6. Make sure your key file has the right permission.

```bash
chmod 600 <YOUR_PRIVATE_KEY_FILE>
```

For example:

```bash
chmod 600 .ssh/tz-147-pvt-key
```

7. Create config file. Make sure to replace the IPs and the path to private key file (in bold below) with your values.

```bash
cat > ~/.ssh/config <<EOF
Host powervs_l4_jumpserver
  HostName 52.116.129.27
  user root
  IdentityFile ~/.ssh/tz-147-pvt-key

Host powervs_l4_pvs
  HostName 10.51.0.151
  user root
  IdentityFile ~/.ssh/tz-147-pvt-key
  ProxyJump powervs_l4_jumpserver
EOF
```

Sample output:

![Create config file](../images/cloudshell/cloud-shell-config.png)

8. Make sure the config file has the right permission.

```bash
chmod 600 ~/.ssh/config
chmod 700 ~/.ssh
```

9. Connect to remote server.

```bash
ssh powervs_l4_pvs
```

Sample output:

![SSH connection successful](../images/cloudshell/cloud-shell-ssh-success.png)

## Sample scp command for file transfer

Here is the sample scp command, in case you need to transfer a file to the remote server via the jump server.

1. In IBM Cloud shell, enter the user directory.

```bash
cd
```

2. Create a sample test file.

```bash
hostname > test.txt
```

Sample output:

![Create test file](../images/cloudshell/cloud-shell-test-file.png)

3. Transfer the test file to the remote server.

```bash
scp test.txt powervs_l4_pvs:/tmp
```

Sample output:

![SCP transfer](../images/cloudshell/cloud-shell-scp.png)

4. To confirm the file is transferred successfully to the remote server, first ssh to the remote server.

```bash
ssh powervs_l4_pvs
```

5. Check the file transferred.

```bash
ls -l /tmp/test.txt
```

6. Check the content of the file.

```bash
cat /tmp/test.txt
```

Sample output:

![Verify file transfer](../images/cloudshell/cloud-shell-verify.png)