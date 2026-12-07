# AR / VR projects

**Course:** Augmented and Virtual Reality (B19CS7041) · School of Computer Science and Engineering, REVA University
**Student:** Sriram Kundapur · R23EA122 · B.Tech CSE (AI & ML), section AIML B

Two separate projects. Both run in a web browser with **WebXR**, so there is nothing to install on the headset or phone.

| Folder | Project | What it does | Runs on |
|---|---|---|---|
| [`AR/`](AR/) | **SPARC rocket in AR** | Places the 30-part SPARC rocket in the real world. Expand it, tap parts to identify them, switch between tabletop and life size. | Android phone (Chrome, ARCore) or Meta Quest 3 for markerless AR; any phone with a camera for marker AR |
| [`VR/`](VR/) | **VR car assembly + SPARC rocket VR** | Two explodable Fusion 360 assemblies in VR. Grab parts with the controllers, expand and assemble, and read what each part does. | Meta Quest 2 / 3 / Pro (Quest Browser); desktop browser as a 3D preview |

## Live demo (GitHub Pages)

Once GitHub Pages is switched on for this repository (Settings → Pages → *Deploy from a branch* → `main` / `root`), the projects are live at:

- Home: `https://sriram320.github.io/ar-vr-project/`
- AR, markerless: `https://sriram320.github.io/ar-vr-project/AR/`
- AR, marker: `https://sriram320.github.io/ar-vr-project/AR/marker.html`
- VR car assembly: `https://sriram320.github.io/ar-vr-project/VR/car-assembly/`
- VR SPARC rocket: `https://sriram320.github.io/ar-vr-project/VR/sparc-rocket/`

WebXR and the camera only work over **HTTPS** (or `localhost`), which GitHub Pages provides.

## Repository layout

```
ar-vr-project/
├── index.html                 landing page linking both projects
├── AR/                        AR project (separate, self-contained)
│   ├── index.html             markerless WebXR AR (hit-test placement)
│   ├── marker.html            marker-based AR (A-Frame + AR.js, Hiro marker)
│   ├── js/sparc-rocket-model.js   the 30-part rocket as a reusable Three.js model
│   ├── markers/               hiro.png (print this), patt.hiro, camera_para.dat
│   ├── docs/screenshots/
│   ├── presentation/          AR project presentation (.pptx)
│   └── README.md
└── VR/                        VR project (separate, self-contained)
    ├── index.html             launcher for the two VR models
    ├── car-assembly/          VR car assembly viewer
    ├── sparc-rocket/          SPARC rocket VR viewer
    ├── fusion/                Fusion 360 API script that builds the rocket assembly
    ├── docs/screenshots/
    ├── presentation/          VR project presentation (.pptx)
    └── README.md
```

## Run locally

```bash
git clone https://github.com/sriram320/ar-vr-project.git
cd ar-vr-project
python -m http.server 8000
# open http://localhost:8000 on this computer
```

To test on a phone or headset from your own machine you need HTTPS, for example `npx http-server -S` with a self-signed certificate, or simply use the GitHub Pages link.
