# Block Craft — Voxel Sandbox

A browser-playable voxel sandbox game. Deployed via GitHub Pages from this repo.

## Play in browser

Once GitHub Pages is enabled for this repo, the game lives at:

**https://leo-markopoulos.github.io/block-craft-game/**

No install needed — just open the link and click **Play**.

## Controls

| Key | Action |
| --- | --- |
| **WASD** | Move |
| **Mouse** | Look |
| **Space** | Jump (or fly up) |
| **Shift** | Sprint |
| **Ctrl** | Fly down |
| **F** | Toggle fly mode |
| **Left Click** | Break block |
| **Right Click** | Place block |
| **1–9** | Select hotbar slot |
| **Scroll** | Cycle hotbar |
| **Esc** | Release mouse |

## How it works

The web build is a self-contained static site:

- `index.html` — entry point with HUD overlay and start screen
- `style.css` — UI styling (crosshair, hotbar)
- `src/main.js` — Three.js scene, render loop, input
- `src/world.js` — chunked voxel world, procedural terrain
- `src/mesher.js` — chunk meshing with hidden-face culling
- `src/blocks.js` — block registry
- `src/player.js` — first-person controller with AABB collision
- `src/noise.js` — seeded value-noise (no deps)
- `src/raycast.js` — voxel DDA for block picking

Three.js is loaded as an ES module from a CDN via `importmap`, so the project requires **no build step**.

## Local development

Just serve the directory with any static server:

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

## Deployment

GitHub Actions (`.github/workflows/deploy.yml`) publishes the entire repo to GitHub Pages on every push to `main`. To enable:

1. Repo Settings → Pages → Source: **GitHub Actions**.
2. Push to `main`. The workflow uploads the repo as a Pages artifact and deploys it.

## Original Python source

This project began as a Python voxel sandbox using `pyglet` + `moderngl`. That source is preserved in the [`python/`](./python) directory but cannot run in the browser; the JavaScript port at the root of this repo is the playable version.
