# Security Best Practices

## Overview

This document outlines security best practices for deploying the IBM i Sample Database MCP Server to IBM Cloud Code Engine.

## ⚠️ Important Security Considerations

### 1. Sensitive Files Protection

The following files contain sensitive information and **MUST NOT** be committed to version control:

- **`.env`** - Contains IBM Cloud API keys and configuration
- **`mapepire.ini`** - Contains IBM i credentials (username/password)

These files are already excluded in [`.gitignore`](../../.gitignore).

### 2. Credential Management

#### Local Development

For local development, credentials are stored in:
- **`mapepire.ini`** - IBM i connection details (host, port, username, password)
- **`.env`** - IBM Cloud API keys and deployment configuration

**Best Practices:**
- Never commit these files to Git
- Use strong, unique passwords
- Rotate credentials regularly
- Limit file permissions: `chmod 600 mapepire.ini .env`

#### Production Deployment (Code Engine)

For production, credentials are managed securely using **IBM Cloud Code Engine Secrets**:

1. **Mapepire Configuration Secret**
   - Created from `mapepire.ini` file
   - Mounted as a file in the container at `/app/mapepire.ini`
   - Not exposed as environment variables
   - Command: `ibmcloud ce secret create --name mapepire-config --from-file mapepire.ini=./mapepire.ini`

2. **Registry Access Secret**
   - Uses IBM Cloud API key for container registry authentication
   - Stored securely in Code Engine
   - Command: `ibmcloud ce registry create --name mcp-icr-secret --server us.icr.io --username iamapikey --password $IBM_CLOUD_API_KEY`

### 3. Alternative: Using IBM Secrets Manager

For enhanced security, consider using **IBM Secrets Manager** to store credentials:

```bash
# Store credentials in Secrets Manager
ibmcloud secrets-manager secret-create \
  --secret-type=arbitrary \
  --name=ibmi-mapepire-config \
  --secret-data='{"host":"your-host","port":"8070","user":"user","password":"pass"}'

# Reference in Code Engine
ibmcloud ce app create --name $APP_NAME \
  --env-from-secret ibmi-mapepire-config
```

### 4. Network Security

#### Satellite Connector (Recommended)

For secure connectivity between Code Engine and IBM i:

1. **Use IBM Cloud Satellite Connector** to create a secure tunnel
2. Configure Mapepire to connect through the Satellite endpoint
3. No direct internet exposure of IBM i required

Example `mapepire.ini` with Satellite Connector:
```ini
[mapepire]
host = satellite-connector-endpoint.cloud.ibm.com
port = 8070
user = YOUR_IBM_I_USER
password = YOUR_IBM_I_PASSWORD
ignore_tls = false
verify = true
database = *LOCAL
```

#### VPN or Private Endpoints

Alternative secure connectivity options:
- IBM Cloud VPN
- IBM Cloud Direct Link
- Private Service Endpoints

### 5. Access Control

#### Code Engine Application

- **Minimum Scale**: Set to 1 to ensure availability
- **Maximum Scale**: Limit to prevent resource exhaustion
- **IAM Policies**: Restrict who can deploy and manage the application

```bash
# Grant specific users access to Code Engine project
ibmcloud iam user-policy-create user@example.com \
  --roles Editor \
  --service-name codeengine \
  --resource-group-name default
```

#### IBM i User Permissions

Create a dedicated user with minimal permissions:

```sql
-- Create dedicated user for MCP server
CREATE USER MCPUSER PASSWORD('strong-password');

-- Grant only necessary permissions
GRANT SELECT ON SAMPLE.* TO MCPUSER;

-- Revoke unnecessary privileges
REVOKE ALL ON QSYS.* FROM MCPUSER;
```

### 6. Monitoring and Auditing

#### Enable Logging

```bash
# View application logs
ibmcloud ce app logs --name ibmi-sample-db-mcp-server --follow

# Export logs to IBM Cloud Logging
ibmcloud ce app update --name ibmi-sample-db-mcp-server \
  --log-level debug
```

#### Monitor Access

- Enable IBM Cloud Activity Tracker to monitor API calls
- Review Code Engine application metrics regularly
- Set up alerts for unusual activity

### 7. Encryption

#### In Transit

- **TLS/SSL**: Always use HTTPS for Code Engine endpoints
- **Mapepire**: Enable TLS for IBM i connections (`ignore_tls = false`)

#### At Rest

- Code Engine secrets are encrypted at rest by default
- Use IBM Key Protect for additional encryption key management

### 8. Security Checklist

Before deploying to production:

- [ ] `.env` and `mapepire.ini` are in `.gitignore`
- [ ] Strong passwords are used for all credentials
- [ ] IBM i user has minimal required permissions
- [ ] Satellite Connector or VPN is configured for secure connectivity
- [ ] TLS/SSL is enabled for all connections
- [ ] Secrets are stored in Code Engine secrets (not environment variables)
- [ ] IAM policies restrict access to authorized users only
- [ ] Logging and monitoring are enabled
- [ ] Regular security audits are scheduled
- [ ] Credentials rotation policy is in place

### 9. Incident Response

If credentials are compromised:

1. **Immediately rotate all affected credentials**
   ```bash
   # Update IBM i password
   # Update API keys
   # Update Code Engine secrets
   ibmcloud ce secret update --name mapepire-config --from-file mapepire.ini=./mapepire.ini
   ```

2. **Review access logs** for unauthorized activity

3. **Update deployment** with new credentials

4. **Notify security team** if required by policy

### 10. Additional Resources

- [IBM Cloud Code Engine Security](https://cloud.ibm.com/docs/codeengine?topic=codeengine-secure)
- [IBM Secrets Manager](https://cloud.ibm.com/docs/secrets-manager)
- [IBM Cloud Satellite Connector](https://cloud.ibm.com/docs/satellite?topic=satellite-connector-about)
- [IBM i Security Best Practices](https://www.ibm.com/support/pages/ibm-i-security-reference)

## Summary

**Key Takeaways:**
1. ✅ Never commit credentials to version control
2. ✅ Use Code Engine secrets for production deployments
3. ✅ Implement secure network connectivity (Satellite Connector/VPN)
4. ✅ Follow principle of least privilege for IBM i users
5. ✅ Enable monitoring and logging
6. ✅ Regularly rotate credentials
7. ✅ Use TLS/SSL for all connections

By following these security best practices, you can safely deploy and operate the MCP server in production environments.