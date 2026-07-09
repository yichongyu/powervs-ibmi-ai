# IBM Power Virtual Server (PowerVS) Resources

This repository contains tutorials, tools, and resources for working with IBM Power Virtual Server (PowerVS) and IBM i systems.

## 📚 Contents

### Tutorials

- **[AI with IBM i](docs/tutorials/AI-with-IBMi.md)** — Complete guide for integrating AI capabilities with IBM i using watsonx Orchestrate and MCP servers
- **[Connect watsonx.data to DB2 on IBM i](docs/tutorials/Connect-watsonx-data-to-DB2-on-IBMi.md)** — Guide for connecting watsonx.data to DB2 on IBM i via Satellite Connector
- **[Access Remote Server via IBM Cloud Shell](docs/tutorials/Access%20remote%20server%20via%20IBM%20Cloud%20Shell.md)** — Guide for accessing remote servers using IBM Cloud Shell
- **[Access Remote Server via Jump Server from Windows](docs/tutorials/Access%20remote%20server%20via%20jump%20server%20from%20Windows.md)** — Windows-specific guide for jump server access

### Tools

#### MCP IBM i Sample Database Server

Located in [`src/mcp-ibmi-sample-db/`](src/mcp-ibmi-sample-db/), this is a Model Context Protocol (MCP) server that gives AI agents read access to the IBM i SQL sample schema. It is deployable to IBM Cloud Code Engine. See the [MCP Server README](src/mcp-ibmi-sample-db/README.md) for setup and deployment instructions.

#### DB2i Connectivity Examples

Located in [`examples/db2i/`](examples/db2i/), these are Python scripts for testing direct DB2 on IBM i connectivity via ODBC and Mapepire. See the [DB2i Examples README](examples/db2i/readme.md) for setup and usage instructions.

## 🔒 Security

This repository handles sensitive credentials and configuration files. Please review:
- [MCP Server Security Guide](src/mcp-ibmi-sample-db/SECURITY.md)
- The `.gitignore` file to understand what is excluded from version control

**Important:** Never commit files containing actual credentials:
- `.env` files (only `.env.example` should be committed)
- `*.ini` files (only `*.ini.example` should be committed)
- Files starting with `my*` (personal test files)

## 🤝 Contributing

When contributing to this repository:
1. Never commit sensitive credentials or configuration files
2. Use `.example` files as templates for configuration
3. Follow the security guidelines in SECURITY.md
4. Test your changes before submitting pull requests

## 📝 License

[Add your license information here]

## 🆘 Support

For issues or questions:
- Open an issue in this repository
- Refer to the specific documentation in each subdirectory
- Check the tutorials for step-by-step guidance
