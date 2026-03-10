# Panasonic Advance Link Plus for Home Assistant

A Home Assistant custom integration for the [Panasonic Advance Link Plus](https://www2.panasonic.biz/jp/densetsu/haisen/switch_concent/advance/lineup/linkplus/) smart lighting system, commonly installed in Japanese homes.

This integration communicates directly with the Panasonic cloud API using mTLS client certificates, providing:

- **Scene entities** — each Advance Link Plus scene is exposed as a native HA scene
- **Lights editor panel** — a built-in UI to manage groups, scenes, and per-switch brightness without the mobile app

## Screenshots

### Setup

Enter your Advance Link Plus credentials (House ID, Mobile ID, and Token — extracted from the official mobile app's data folder; a rooted phone may be necessary to access these files) and select the ECHONET Lite scene control entity exposed by the [echonetlite_homeassistant](https://github.com/scottyphillips/echonetlite_homeassistant) integration.

![Configuration flow](screenshots/config_flow.png)

### Integration page

Once set up, the integration appears in Settings > Devices & Services. Scene entities are automatically created for each Advance Link Plus scene.

![Integration entries](screenshots/integration_entries.png)

![Integration scenes](screenshots/integration_scenes.png)

### Groups and scene editor

#### Groups list

View all your lighting groups. Edit or delete existing groups, or create new ones.

![Groups list](screenshots/groups.png)

#### Group editor

Rename a group, manage its scenes (with Run, Edit, and Delete buttons), and select which switches belong to it.

![Group editor with scenes and switches](screenshots/group_editor.png)

#### Scene editor

Configure per-switch brightness and on/off state. Dimmable switches show a brightness slider when turned on. Supports three scene types: Custom (per-switch brightness), All Off, and All On (previous brightness).

![Scene editor with per-switch controls](screenshots/scene_editor.png)

## Prerequisites

- A Panasonic Advance Link Plus system with cloud access configured
- The [echonetlite_homeassistant](https://github.com/scottyphillips/echonetlite_homeassistant) integration installed and configured first — this exposes the lighting controller's scene control entity required by this integration
- Your Advance Link Plus credentials (House ID, Mobile ID, Token) — these can be extracted from the official mobile app data folder (root possibly required)

## Installation

### Install using HACS (recommended)

1. Install [HACS](https://hacs.xyz/) if you haven't already.
2. In Home Assistant, go to **HACS > Integrations > ⋮ (top-right menu) > Custom repositories**.
3. Enter the repository URL: `https://github.com/akari-tanuki/ha-panasonic-advance-link-plus`
4. Select **Integration** as the category and click **Add**.
5. Search for **Panasonic Advance Link Plus** in HACS and click **Download**.
6. Restart Home Assistant.
7. Go to **Settings > Devices & Services > Add Integration** and search for **Panasonic Advance Link Plus**.

### Manual installation

1. Download or clone this repository.
2. Copy the `custom_components/advancelinkplus` folder into your Home Assistant `config/custom_components/` directory.
3. Restart Home Assistant.
4. Go to **Settings > Devices & Services > Add Integration** and search for **Panasonic Advance Link Plus**.

## Configuration

| Field | Description |
|---|---|
| **House ID** | Your Advance Link Plus house identifier |
| **Mobile ID** | Your registered mobile device ID |
| **Token** | Your authentication token |
| **App version** | App sequence version (default: `10200`) — leave as-is unless instructed otherwise |
| **ECHONET scene control entity** | The ECHONET Lite number entity used to activate lighting scenes |

Credentials are validated against the Panasonic API before saving.

### Reconfigure

To update credentials after initial setup: go to the integration's page, click the three-dot menu, and select **Reconfigure**.

### Options

The integration options let you customize the sidebar panel:

| Option | Default | Description |
|---|---|---|
| **Sidebar title** | Advance LinkPlus | Name shown in the HA sidebar |
| **Sidebar icon** | `mdi:lightbulb-group` | Material Design icon for the sidebar entry |
| **Show in sidebar** | Off | Whether to show a direct link in the sidebar |

The lights editor panel is always accessible from the integration's page in **Settings > Devices & Services** regardless of the sidebar setting.

## Lights Editor Panel

The built-in panel lets you manage your Advance Link Plus lighting configuration directly from Home Assistant, replacing the need for the mobile app or a separate editor server.

### Groups

- View all lighting groups
- Create new groups (with switch selection)
- Rename or delete existing groups
- Add or remove switches from a group (batched save to avoid API conflicts)

### Scenes

- Create scenes with three operation types:
  - **Custom** — per-switch on/off and brightness control
  - **All Off** — turns all switches in the scene off
  - **All On (previous brightness)** — turns all switches on at their last-used brightness
- **Run** — activate a scene immediately via the ECHONET Lite entity
- **Save and Run** — save changes and activate in one step (stays on the editor page)
- **Save and Close** — save changes and return to the group view
- Delete scenes

## How it works

The integration uses mTLS (mutual TLS) to authenticate with the Panasonic cloud API at `linkplus.advance-link.panasonic.com`. A persistent `aiohttp` session with the embedded client certificate is maintained for the lifetime of the config entry.

The lights editor panel is a single-file [Lit](https://lit.dev/) web component (`www/panel.js`) with no build step. It communicates with the Panasonic API through local REST endpoints (`/api/advancelinkplus/*`) that proxy requests with the mTLS credentials.

Scene activation works by setting the ECHONET Lite scene control entity's value to the scene ID, which triggers the physical lighting controller over the local network.

## License

This project is licensed under the [MIT License](LICENSE.md).
