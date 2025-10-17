# Blender Copilot Chat Add-on

This add-on integrates GitHub Copilot Chat into Blender for generating 3D assets and scripts.

## Features

- Chat panel in Blender UI
- OAuth authentication with GitHub
- Prompt-based asset and script generation
- Script safety analysis and approval
- Asset import with validation
- Local chat history

## Installation

1. Download the add-on files.
2. Install in Blender: Edit > Preferences > Add-ons > Install...
3. Enable the add-on.

## Setup GitHub OAuth App

No setup required! The add-on uses GitHub's built-in Copilot client ID for authentication.

## Dependencies

Install via pip:

- requests
- keyring
- python-magic (optional for file validation)

## Usage

1. Authenticate with GitHub.
2. Enter a prompt in the chat panel.
3. Review and approve scripts if needed.
4. Assets are imported automatically if safe.

## Security

- Scripts are analyzed for dangerous operations.
- Assets are validated for type and size.
- Tokens stored securely in OS keyring.

## Privacy

- Chat history stored locally.
- No telemetry by default.
- Data retention: Local files only.

## Limitations

- Copilot Chat API is not publicly available; this uses a mock implementation.
- For real integration, GitHub would need to provide API access.

## License

MIT
