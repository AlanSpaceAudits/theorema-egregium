# How the Angles Were Measured: Intrinsic and Extrinsic Curvature in the 1879 Spain-Algeria Junction

Scene guide and narration: [`index.html`](https://alanspaceaudits.github.io/theorema-egregium/angles_measured_1879/)

A follow-up to Four Peaks Across the Sea ([`junction_1879/`](../junction_1879/)). It covers what the 1879 observers read on their instruments and what those readings measure. Horizontal angles, read on a levelled circle, measure the surface itself. Vertical angles are sight lines through the air. The video also covers Gauss's measure of curvature in his own words, his Hanover survey and great triangle, Legendre's theorem, and the refraction a flat surface would need to fit the same vertical angles.

## Contents

- `index.html`: every scene with a still, why it is in the video, the math, and the narration. Click a still to enlarge it.
- `guide/`: the scene stills.
- `video/`: the scripts that draw the scenes, and the page images they show (`video/assets/`).
  - `render.py`: the Cairo scenes. `python3 render.py <scene> <t>` writes one frame; `python3 render.py --only <scene>` renders one scene. Needs pycairo and ffmpeg.
  - `canvas.py`: the drawing helpers `render.py` uses.
  - `tangent_planes.py`, `theta_planes.py`: the Blender scenes of the level planes and plumb lines.
  - `compose_blender.py`: the labels laid over the Blender frames.
  - `thumb.py`: the thumbnail.

The instrument tours and the GeoGebra constructions are screen captures of interactive models, so these scripts do not rebuild them.

## Where each part comes from

| Part of the video | Sources | Related in this repository |
|---|---|---|
| Curvature in Gauss's own words, two legs and two arcs | Gauss (1902), Arts. 12, 13, 19, 28; Gauss's Abstract, p. 48 | [`four_ways/`](../four_ways/), [`gauss_sim/`](../gauss_sim/) |
| Gauss's Hanover survey, the heliotrope, the great triangle | Gauss (1903), Werke IX, pp. 300, 314, 367, 440, 461; Gerling (1839), pp. 46, 68-69 | [`hanover_1821/`](../hanover_1821/), [`gauss_great_triangle/`](../gauss_great_triangle/) |
| The 1879 lights, the projector, the Brunner circle, one reading | Ibáñez & Perrier (1886), pp. 1-18, 83, Plates II and III | [`junction_1879/`](../junction_1879/) |
| Levelled angles and chords, the 1879 quadrilateral, the bases, Legendre's theorem | Ibáñez & Perrier (1886), pp. 86-93, 274; Ibáñez (1865); Ferrero (1899); Legendre (1787) | [`junction_1879/`](../junction_1879/), [`raw_excess/`](../raw_excess/) |
| Vertical angles and refraction on the longest line | Ibáñez & Perrier (1886), pp. iii-iv, 83, 92 | [`refraction/`](../refraction/), [`mos_1879_response/`](../mos_1879_response/) |

## References

Ferrero, A. (1899). Rapport sur les triangulations présenté à la douzième Conférence générale à Stuttgart en 1898. Florence: Barbèra.

Gauss, C. F. (1902). General investigations of curved surfaces of 1827 and 1825 (J. C. Morehead & A. M. Hiltebeitel, Trans.). Princeton: Princeton University Library.

Gauss, C. F. (1903). Werke, Band IX: Geodäsie (L. Krüger, Ed.). Göttingen: Königliche Gesellschaft der Wissenschaften.

Gerling, C. L. (1839). Beiträge zur Geographie Kurhessens. Kassel.

Ibáñez, C. (1865). Base centrale de la triangulation géodésique d'Espagne. Madrid: Rivadeneyra.

Ibáñez, C., & Perrier, F. (1886). Jonction géodésique et astronomique de l'Algérie avec l'Espagne, exécutée en commun en 1879. Paris: Imprimerie nationale.

Legendre, A.-M. (1787). Mémoires de l'Académie Royale de Paris, p. 358, as cited in Gauss (1902), notes, p. 77.

Aether Cosmology Research Group. Pre-release draft, December 2026.
