# AR project — SPARC rocket in augmented reality

Places the SPARC Rocketry Team's solid-fuel rocket in the real world through the phone camera. The rocket is the same 30-part model as the Fusion 360 assembly (`SPARC_Rocket`) and the VR viewer: same part names, dimensions, colours and exploded layout.

**Student:** Sriram Kundapur · R23EA122 · AIML B · REVA University
**Course:** Augmented and Virtual Reality (B19CS7041)

## Demo

*Screen recordings of the working models in a desktop browser. Marker AR was recorded with a simulated camera showing the printed Hiro marker moving on a desk. Click a GIF for the full-quality MP4.*

| Marker mode | App preview |
|---|---|
| [![Marker AR: the rocket tracks a moving Hiro marker and expands on it](docs/videos/ar_marker.gif)](docs/videos/ar_marker.mp4) | [![AR app preview: expand, select the parachute, orbit, assemble](docs/videos/ar_preview.gif)](docs/videos/ar_preview.mp4) |
| The rocket follows the moving marker, expands, turns and reassembles | Expand, click the parachute, orbit, assemble |

## Two AR modes

| Mode | File | How it tracks | Devices |
|---|---|---|---|
| **Markerless** | `index.html` | WebXR `immersive-ar` with **hit-testing**: the phone finds the floor or a table, a ring shows where the rocket will stand, tap to place | Android phone with ARCore + Chrome; Meta Quest 3 (passthrough) |
| **Marker** | `marker.html` | **AR.js** pattern tracking of the printed **Hiro marker** (`markers/hiro.png`); the rocket lies across the marker | Any phone or laptop with a camera, including iPhone (Safari) |

On a device without AR, `index.html` opens as an interactive 3D preview with the same controls.

## Features

- Tap-to-place on real surfaces with a placement reticle and a soft contact shadow
- **Expand / Assemble** slider and buttons: the 30 parts separate in a staggered sequence
- **Tap a part** to see its name, what it does and its Fusion component name
- Cyan callout labels on the key parts (toggle on/off)
- **Tabletop (34 cm) ↔ Life size (1.12 m)** scale switch, rotate, and move (re-place)
- Marker mode: live tracking indicator, turn button, tap-to-identify

## Technology

| Piece | Used for |
|---|---|
| Three.js r128 | Rendering, geometry, materials, raycasting |
| WebXR Device API (`immersive-ar`, `hit-test`, `dom-overlay`) | Markerless AR session, surface detection, HTML controls over the camera view |
| A-Frame 1.3 + AR.js 3.4.5 | Marker AR: camera feed, Hiro pattern detection and pose |
| `js/sparc-rocket-model.js` | The rocket as one reusable module: 30 parts, 156 meshes, explode logic, labels, picking |

## Run it

1. Open `https://sriram320.github.io/ar-vr-project/AR/` on an ARCore Android phone in Chrome → **Start AR** → move the phone slowly until the ring appears → tap.
2. No ARCore / iPhone: print `markers/hiro.png` (or show it on another screen), open `marker.html`, allow the camera and point it at the marker.

Camera access needs HTTPS — use GitHub Pages or another HTTPS server, not `file://`.

## Testing done

- 3D preview renders the 30 parts and expands correctly in desktop Chrome (headless, SwiftShader).
- Marker mode was tested with a simulated camera feed showing the Hiro marker: AR.js locked on (`markerFound`) and the rocket rendered and expanded on the marker — see `docs/screenshots/`.
- Markerless WebXR AR needs a real ARCore phone or Quest 3; check it on the device before the demo.

## Limitations

- Markerless AR is not available in iPhone Safari (no WebXR) — use marker mode there.
- Marker tracking needs good light and a flat, uncreased marker; it drifts when the marker is small in the frame.
- Rocket dimensions are estimated from the team's renders, not from the official drawings.

## Presentation and report

[`presentation/AR_Project_SPARC_Rocket_AR.pptx`](presentation/AR_Project_SPARC_Rocket_AR.pptx) — 13 slides: problem, objectives, model, architecture, tracking, workflow, results, repository, limitations.

Project report: [`report/AR_Project_Report_SPARC_Rocket_AR.docx`](report/AR_Project_Report_SPARC_Rocket_AR.docx).
