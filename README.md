# Brew Board for Home Assistant

What is on tap, and what is fermenting. [Lire en français](README.fr.md)

> **Beta.** Made by a homebrewer in spare time, without any promise of support.

![The taps](docs/images/taps-en.png)
![Editing a beer](docs/images/edit-en.png)

- **Taps**: as many as you have. Name, style, malts, hops, gravities, IBU, SRM and kegging date. Alcohol is calculated, and the glass takes the color of the beer.
- **Fermenters**: uses gravity and temperature sensors that Home Assistant already has, such as those of the [Tilt Hydrometer BLE](https://www.home-assistant.io/integrations/tilt_ble/) integration. Adds a correction, the alcohol made so far, and tells you when readings stop.
- **Sending**, all optional: Brewfather (Custom Stream), LABAQ, or any address that accepts what the Tilt app sends.
- **One card** for wall tablets, computers and phones. Edit a beer by touching it.

## Install

1. In Home Assistant, open **Settings > Marketplace** (HACS before version 2026.11) and add this repository by its link, as an integration.
2. Install **Brew Board** and restart Home Assistant.
3. Open **Settings > Devices & services > Add integration > Brew Board**. Choose how many taps you have.
4. On the Brew Board page, use **Add a fermenter** if you have a hydrometer.
5. Reload your browser page (Ctrl+F5), or close and reopen the app. Otherwise the card shows "Configuration error".
6. Add the **Brew Board** card to a dashboard.

## Card

| Option | Values | Default |
|---|---|---|
| `view` | `all`, `taps`, `fermentation` | `all` |
| `columns` | 1 to 6, on wide screens | automatic |
| `title` | text | none |
| `editable` | `true`, `false` | `true` |

## Good to know

- **Correction**: put the hydrometer in plain water. If it shows 1.004 instead of 1.000, set the correction to -0.004.
- **Sending** happens every 60 minutes by default and never faster than every 15 minutes. Only fresh readings are sent, and missed ones are not sent later.
- **"Last sent"** means the service accepted the reading. The service may still ignore it, for example when no batch is linked to the hydrometer.
- **Tested for real** with LABAQ. Brewfather sending follows its documentation but was only tested against a simulated server. Tell us if it works for you.
- **Air bubbles** on a hydrometer make the gravity read too high. Spin it gently to release them.
- **Your addresses are private keys.** They are hidden from the logs and the diagnostics file. Home Assistant stores them unencrypted, like those of other integrations.
- Alcohol is an estimate: (original gravity - final gravity) x 131.25.

Not affiliated with Tilt, Brewfather or LABAQ. [MIT license](LICENSE).
