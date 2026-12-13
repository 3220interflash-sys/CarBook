# Development

How the app and website are built, and the tools we use while building them.

## Where the code lives
The app's own files stay in the main folder, not in here: `index.html`, `app.js`, `strings.js`, `styles.css`, `sw.js`, `manifest.webmanifest`, the icons and `privacy.html`.
They have to stay there because the live app address (https://3220interflash-sys.github.io/CarBook/) and every phone that has installed the app load them from that spot. Moving them would break the link and installed copies.

The public website is in `website/` (live at https://3220interflash-sys.github.io/CarBook/website/).

`CLAUDE.md` in the main folder explains how the app is organised and the rules it follows.

## Tools
| Tool | What it does |
|---|---|
| `tools/build-catalogue.py` | Rebuilds the parts catalogue (`catalogue.js` and its wording in `strings.js`) from `research/maintenance-checklist/items.json`. Run `python3 development/tools/build-catalogue.py`, then bump `VERSION` in `sw.js`. |
| `tools/app-screenshots.js` | Retakes the six app screenshots the website shows. Start the app with `python3 -m http.server 8080`, then run `node development/tools/app-screenshots.js`. |

| `tools/build-preview.py` | Builds a one-file copy of the app for the claude.ai preview, where the Ask chat gives real AI answers and fill-up photos can be read. Run `python3 development/tools/build-preview.py <output.html>` and publish it to https://claude.ai/artifact/CUDveuD7fsTdbfHFifAzKB with capabilities `{"sample": {"images": true}}`. |

New development notes, scripts and technical plans (for example the photo-reading server or the Play Store packaging) go in this folder.

## Design explorations
| Folder | What it is |
|---|---|
| `sleek-look/` | The sleek look from the owner's reference screen, mocked up on the real app (not applied): 17 screens now and sleek side by side, and the styling layer `sleek.css`. |
