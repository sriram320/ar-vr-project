# VR project — VR car assembly and SPARC rocket

Two interactive, explodable assemblies modelled in **Autodesk Fusion 360** and experienced in **virtual reality** on a Meta Quest headset through WebXR. The car was modelled in Fusion as `VR_Car_Assembly`; the VR viewer presents it as a simplified 27-part web model. The goal is learning by taking things apart: see every part, pull it out with your hand, and read what it does.

**Student:** Sriram Kundapur · R23EA122 · AIML B · REVA University
**Course:** Augmented and Virtual Reality (B19CS7041)

## Demo

*Screen recordings of the working models in a desktop browser. Click a GIF for the full-quality MP4.*

| VR car assembly | SPARC rocket |
|---|---|
| [![VR car assembly: orbit, expand, select the engine, assemble](docs/videos/vr_car_assembly.gif)](docs/videos/vr_car_assembly.mp4) | [![SPARC rocket VR: expand, select the parachute, orbit, assemble](docs/videos/vr_sparc_rocket.gif)](docs/videos/vr_sparc_rocket.mp4) |
| Orbit, expand all 27 parts, click the engine, assemble | Expand all 30 parts, click the parachute, orbit, assemble |

## The two models

| Model | Folder | Parts | What it teaches |
|---|---|---|---|
| **VR car assembly** | `car-assembly/` | 27 | How a car is built up: body shell, hood, glass, side panels, bumpers, lights, seats, steering, radiator, battery, engine, gearbox, exhaust, drive shaft, differential, suspension, wheels, axles and ladder chassis |
| **SPARC rocket** | `sparc-rocket/` | 30 | A student solid-fuel rocket: nosecone, parachute recovery, avionics bay (flight computer, telemetry, arming switch, XT60 power), fin can and solid rocket motor (casing, BATES grains, closures, nozzle) |

The SPARC rocket in Fusion 360 (`SPARC_Rocket`, project *SPARC Rocket VR*): 30 components, 29 joints (26 rigid + 3 sliders for nosecone separation, parachute ejection and motor loading), an exploded layout, zero interferences, all timeline features healthy. `fusion/Finish_SPARC_Rocket/` holds the Fusion API script that builds and checks it.

## Interaction

| Desktop browser | Meta Quest (VR) |
|---|---|
| Drag to orbit, scroll to zoom | Walk around the model at real height |
| Click a part → name and description | **Trigger** on a part → identify it; trigger on a panel button → press it |
| Slider / **Expand all** / **Assemble** / **E** key | **Thumbstick up/down** → expand or assemble |
| Labels on/off, Reset | **Grip on a part** → pull it out by hand; **grip on empty space** → move the whole model; thumbstick left/right → turn it |

Floating VR panels show the selected part and the controls; parts come apart in a staggered order, outer parts first.

## Technology

| Piece | Used for |
|---|---|
| Autodesk Fusion 360 + Fusion API (Python) | CAD modelling, joints, exploded layout, verification |
| Three.js r128 | Rendering, materials, raycasting |
| WebXR Device API (`immersive-vr`, `local-floor`) | VR session, head and controller tracking |
| Canvas textures | Callout labels and in-headset UI panels |

## Run it

1. Put on the Quest, open the **Meta Quest Browser** and go to `https://sriram320.github.io/ar-vr-project/VR/`.
2. Choose a model, press **Enter VR**, and stand back from the model.

The Oculus Go is not supported (its browser has no modern WebXR). On a computer the same pages work as a 3D viewer.

## Testing done

- Both viewers render, expand and assemble in desktop Chrome (headless, SwiftShader); screenshots in `docs/screenshots/`.
- The Fusion rocket assembly was verified inside Fusion: 30 parts, 29 joints, 3 sliders travel fully and return, 0 interferences, 158 healthy timeline items.
- In-headset use needs a Quest; check it on the device before the demo.

## Limitations

- Rocket dimensions are estimated from the team's renders, not from official drawings.
- The car is a simplified educational assembly, not a specific production car.

## Presentation and report

[`presentation/VR_Project_Car_Assembly_and_SPARC_Rocket.pptx`](presentation/VR_Project_Car_Assembly_and_SPARC_Rocket.pptx) — 14 slides: problem, objectives, both models, Fusion 360 modelling, architecture, interaction design, walkthroughs, results, repository, limitations.

Project report: [`report/VR_Project_Report_Car_Assembly_and_SPARC_Rocket.docx`](report/VR_Project_Report_Car_Assembly_and_SPARC_Rocket.docx).
