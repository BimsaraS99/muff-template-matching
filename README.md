<div align="center">

# MUFF-TM: Multichannel Feature Fusion Template Matching

### Rotation-Invariant, Deformation-Compensated Shape Matching for Point Localization on Flat Objects

<em>From a single template image with marked points, MUFF-TM finds matching objects at any rotation, compensates for stretching, shearing, and bending, rejects non-matching shapes, and outputs the pixel position of each point. No training is required.</em>

Official implementation of the paper<br>
[**Vision incorporated MUltichannel Feature Fusion Template Matching (MUFF-TM) and real-time sub-pixel coordinate localization for 2D textile surface in ultrasonic tacking systems**](https://doi.org/10.1016/j.rineng.2026.111491)<br>
*Results in Engineering*, vol. 31, 111491, 2026

Bimsara Sandaruwan Kahandawala<sup>1,3,†</sup>,
Rizma Nalmi<sup>4,†</sup>,
Buddhika Amila Kumara Sodige<sup>5</sup>,
Kasun Subasinghage<sup>5</sup>,<br>
Bhagya Nathali Silva<sup>1,3</sup>,
Ruchire Eranga Wijesinghe<sup>2,3</sup>,
Seong Tak Woo<sup>6,*</sup>

<sub>
<sup>1</sup> Department of Information Technology, SLIIT, Sri Lanka ·
<sup>2</sup> Department of Electrical and Electronic Engineering, SLIIT, Sri Lanka<br>
<sup>3</sup> Center for Excellence in Informatics, Electronics & Transmission (CIET), SLIIT, Sri Lanka<br>
<sup>4</sup> University of Moratuwa, Sri Lanka ·
<sup>5</sup> University of Sri Jayewardenepura, Sri Lanka ·
<sup>6</sup> Dong Seoul University, Republic of Korea<br>
<sup>†</sup> Equal contribution · <sup>*</sup> Corresponding author
</sub>

[![Paper](https://img.shields.io/badge/Paper-Results%20in%20Engineering-b31b1b.svg)](https://doi.org/10.1016/j.rineng.2026.111491)
[![DOI](https://img.shields.io/badge/DOI-10.1016%2Fj.rineng.2026.111491-blue.svg)](https://doi.org/10.1016/j.rineng.2026.111491)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.11-5C3EE8.svg?logo=opencv&logoColor=white)](https://opencv.org/)

[[`Paper`](https://doi.org/10.1016/j.rineng.2026.111491)]
[[`Results`](#results)]
[[`Installation`](#installation)]
[[`Getting Started`](#getting-started)]
[[`Method`](#method)]
[[`BibTeX`](#citing-muff-tm)]

<img src="assets/synthetic_examples.jpg" width="95%" alt="Three templates with numbered points, and the MUFF-TM output on rotated pieces that are stretched, sheared, and bent. The points follow the deformed shape, and a different shape is rejected">

<em>MUFF-TM on synthetic examples. (a) Template with user-defined points. (b–d) Output on pieces that are rotated and also stretched, sheared, or bent by 15%.<br>The dashed line is the original shape. The points follow the deformed piece, not the dashed line. (e) A different shape is rejected. Pieces must not touch each other.<br>Points are computed by the code in this repository. Numbers, dashed lines, and labels are added for display.</em>

<br>

<img src="assets/detection_result.jpg" width="62%" alt="Input image with two fabric pieces and one unrelated object, and the output with localized tacking points">

<em>(a) Input image. (b) Output. The points are localized on both matching pieces, and the unrelated object is rejected.</em>

</div>

## Overview

**MUltichannel Feature Fusion Template Matching (MUFF-TM)** localizes predefined points on flat objects in a camera image. Given one template image and a set of user-defined points, it detects the matching objects, estimates the orientation of each object, and maps the points onto it. The mapping compensates for local deformation, such as stretching and bending. MUFF-TM matches the shape of an object instead of its surface texture and requires no training.

The method can be applied to flat objects with a clear outline. The paper applies it to fabric pieces in ultrasonic tacking, and all reported results are for fabric.

- **Training-free.** A template is built from a single image. No dataset, annotation, or GPU is required.
- **Texture-independent.** Matching uses a binary shape mask. Plain, patterned, and textured surfaces are processed in the same way.
- **Multi-instance.** Multiple objects are detected in one image, and other shapes are rejected.
- **Deformation-compensated.** Each point is mapped relative to its nearest matched reference point, not by a global rotation alone.

We provide the algorithm and a desktop application for creating templates and localizing points.

<details>
<summary><b>Abstract</b></summary>

Temporary stitches are essential in apparel manufacturing as they temporarily secure fabric pieces to prevent misalignment during machine sewing and ensure high-quality results. Manual ultrasonic tacking machines were introduced to enhance the precision of this process; however, the necessity for expert operators remains a major constraint. This work introduces a real-time system for ultrasonic tacking machines that combines vision-guided single-modal MUltichannel Feature Fusion Template Matching (MUFF-TM) to autonomously identify and align tacking points on textiles with sub-pixel spatial accuracy. To overcome the limitations of classic feature-based algorithms on smooth and deformable fabrics, the proposed method utilizes macro-contour extraction and equidistant boundary sampling rather than relying on unstable local textures. Experimental results demonstrate that MUFF-TM achieves a 100% target detection rate with a highly stable Mean Absolute Error (MAE) of under 5 pixels across various dynamic conditions, including changes in orientation, illumination, scale, and non-rigid deformation. By significantly outperforming traditional algorithms (SIFT, SURF, and ORB) in spatial precision, the developed software interface offers a robust, versatile, and scalable solution for advancing automated precision in the apparel industry.

</details>

<p align="center">
  <img src="assets/system_overview.jpg" width="85%" alt="Manual tacking, the MUFF-TM algorithm, and the automated tacking machine">
  <br>
  <em>Application in the paper: ultrasonic tacking. (a–c) Manual tacking. (d) The MUFF-TM algorithm. (e–g) The automated tacking machine.<br>This repository contains (d) and its user interface. Camera-to-robot mapping and machine control are not included.</em>
</p>

## Updates

- **[2026/12]** We release an updated implementation of MUFF-TM and its desktop application.
- **[2026/06/10]** The paper is available online in [Results in Engineering](https://doi.org/10.1016/j.rineng.2026.111491) (open access).

## Results

> [!NOTE]
> All results are taken from the paper. This repository provides the implementation (see [Differences from the Paper](#differences-from-the-paper)).

We compare MUFF-TM with SIFT, SURF, and ORB on 220 test images with a resolution of 1280 × 720. The images cover changes in orientation, illumination, number of instances, scale, and deformation. Each cell reports the number of missed points and the mean absolute error (MAE) in pixels. MUFF-TM detects all points, with an MAE of 2.17 to 4.68 px across the five conditions.

| Method | Orientation<br>misses / MAE | Illumination<br>misses / MAE | Multiple instances<br>misses / MAE | Scale<br>misses / MAE | Deformation<br>misses / MAE | Average<br>detection rate |
| :-- | :-: | :-: | :-: | :-: | :-: | :-: |
| **MUFF-TM** | **0 / 2.45** | **0 / 2.72** | **0 / 2.74** | **0 / 2.17** | **0 / 4.68** | **100%** |
| SIFT | 0 / 244.64 | 21 / 187.27 | 96 / 384.88 | 9 / 365.54 | 6 / 168.06 | 75.5% |
| SURF | 36 / 248.85 | 39 / 244.74 | 99 / 345.90 | 30 / 357.26 | 12 / 278.24 | 48% |
| ORB | 51 / 339.39 | 63 / 2076.2 | 108 / 414.79 | 48 / 573.35 | 27 / 484.02 | 23.8% |

<p align="center"><em>Comparison with feature-based methods (Table 6 of the paper).</em></p>

<details>
<summary><b>Results for each test condition</b> (Table 5 of the paper)</summary>

| Condition | Level | Images | Detected points | Missed points | MAE (px) | RMSE (px) | STD (px) |
| :-- | :-- | :-: | :-: | :-: | :-: | :-: | :-: |
| Orientation | 0° | 20 | 60 | 0 | 2.14 | 2.38 | 1.06 |
| | 30° | 20 | 60 | 0 | 2.29 | 2.52 | 1.04 |
| | 60° | 20 | 60 | 0 | 2.37 | 2.69 | 1.26 |
| | 180° | 20 | 60 | 0 | 2.99 | 3.53 | 1.88 |
| Illumination | 10 lux | 20 | 60 | 0 | 1.94 | 2.19 | 1.02 |
| | 20 lux | 20 | 60 | 0 | 2.80 | 3.26 | 1.68 |
| | 30 lux | 20 | 60 | 0 | 3.40 | 5.17 | 3.89 |
| Multiple instances | 2 pieces | 9 | 54 | 0 | 2.37 | 2.97 | 1.79 |
| | 3 pieces | 11 | 99 | 0 | 2.96 | 3.94 | 2.59 |
| Scale | 1.2× | 20 | 60 | 0 | 2.32 | 2.70 | 1.38 |
| | 0.85× | 20 | 60 | 0 | 2.02 | 2.36 | 1.21 |
| Deformation | 5–10% | 13 | 39 | 0 | 4.49 | 6.60 | 4.84 |
| | 11–15% | 7 | 21 | 0 | 5.05 | 7.49 | 5.53 |

</details>

<details>
<summary><b>Qualitative comparison</b> (Figure 13 of the paper)</summary>

<p align="center">
  <img src="assets/comparison.jpg" width="70%" alt="SIFT, ORB, SURF, and MUFF-TM under deformation, low illumination, multiple instances, and scaling">
  <br>
  <em>(1) SIFT. (2) ORB. (3) SURF. (4) MUFF-TM.</em>
</p>

</details>

<details>
<summary><b>Fabric categories</b> (Figure 6 of the paper)</summary>

<p align="center">
  <img src="assets/fabric_samples.jpg" width="50%" alt="Plain, simple patterned, complex patterned, and textured fabric samples">
  <br>
  <em>(a) Plain. (b) Simple pattern. (c) Complex pattern. (d) Complex texture.</em>
</p>

</details>

## Installation

The code requires Windows, Python 3.10 or 3.11, and a USB camera or webcam. Clone the repository and install the dependencies in a virtual environment:

```shell
git clone https://github.com/BimsaraS99/muff-template-matching.git
cd muff-template-matching

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

By default, the application uses camera index 1, which is usually an external USB camera. To use a built-in webcam, replace `cv2.VideoCapture(1, cv2.CAP_DSHOW)` with `cv2.VideoCapture(0, cv2.CAP_DSHOW)` in both places in [`main.py`](main.py).

## Getting Started

Start the desktop application with:

```shell
python main.py
```

<p align="center">
  <img src="assets/home_screen.png" width="60%" alt="MUFF-TM home screen">
</p>

The workflow has two stages. A template, called a *style* in the application, is created once for each shape. It is then used to localize the points on new objects. The camera should point straight down and stay at the same height in both stages. We recommend a plain background with clear contrast to the object.

### Template Creation

1. Click **Add New Style**, place the object under the camera, and click **CAPTURE IMAGE**.
2. Set the edge threshold with the slider and click **CHANGE THRESHOLD**. Repeat until the green contour follows the object boundary. Values of 200–300 are a good starting point.
3. Enter a style name and click **SELECT TAGGING POSITIONS**.
4. Check the preview and press any key. Click each point on the object, then press any key to finish.

### Point Localization

1. Click **Select Style**, choose a style from the list, and click **CHOOSE STYLE**.
2. Place one or more objects under the camera in any orientation. Keep hands out of the camera view.
3. Click **FIND TAGGING POSITIONS**.

When a match is found, the input image, the annotated image, and `coordinates.txt` are saved to `Data/<run number>/`. Coordinates are given in pixels of the 1280 × 720 image:

```text
fabric, point, x, y
1, 1, 961.14, 362.73
1, 2, 738.38, 376.21
1, 3, 487.34, 420.25
```

### Python API

Once a style is saved, the algorithm can be run on an image without the application:

```python
import cv2
from point_localization import output_positions_main_function

image = cv2.imread("table.jpg")
result, objects = output_positions_main_function("my_style", image)

for number, points in enumerate(objects, start=1):
    print(f"Object {number}: {points}")  # [(x, y), ...] in pixels of the 1280 x 720 image

cv2.imwrite("result.jpg", result)
```

## Method

MUFF-TM processes each input image in five steps.

**1. Shape extraction.** We apply the Scharr operator to the red, green, and blue channels separately and threshold the gradient magnitudes. The three edge maps are combined with a bitwise OR, which preserves edges that are visible in only one channel. The contours are then filled to obtain a binary mask of each object.

<p align="center">
  <img src="assets/shape_extraction.jpg" width="75%" alt="Shape extraction pipeline from the input image to the binary mask">
  <br>
  <em>Shape extraction. (a) Input image. (b) Color channels. (c) Scharr filters. (d) Edge maps. (e) Bitwise OR. (f) Combined edge map. (g) Binary mask.</em>
</p>

**2. Orientation estimation.** Each mask is cropped around its centroid to the template size, $m \times m$ pixels, and rotated in 1° steps. The orientation $\beta$ is the angle that minimizes the XOR difference $D$ between the template $T$ and the rotated mask $R_\theta$:

$$D(\theta) = \sum_{x,y} T(x,y) \oplus R_\theta(x,y), \qquad \beta = \arg\min_\theta D(\theta)$$

**3. Shape classification.** An object is rejected if its normalized difference exceeds a threshold, $D(\beta) / m^2 > \tau$.

**4. Reference point matching.** We detect Harris corners on the template and on the aligned target, and match them by nearest distance. If a quadrant of the template contains no corner, we use the point where its 45° diagonal intersects the shape boundary. This allows the method to handle smooth contours.

<p align="center">
  <img src="assets/reference_points.jpg" width="65%" alt="Corner points C1 to C4 and boundary points B1 and B2 on the template and on a deformed target">
  <br>
  <em>Reference points on (a) the template and (b) a deformed target. C1–C4 are corners. B1 and B2 are diagonal intersections.</em>
</p>

**5. Coordinate mapping.** Each point is defined relative to its nearest reference point on the template. We reconstruct it from the matched reference point on the target using the law of cosines, then rotate it by $\beta$ to obtain its position in the input image.

The implementation is organized as follows:

| File | Description |
| :-- | :-- |
| [`main.py`](main.py) | Desktop application |
| [`shape_extraction.py`](shape_extraction.py) | Shape extraction (step 1) |
| [`shape_matching.py`](shape_matching.py) | Orientation estimation and shape classification (steps 2–3) |
| [`coordinate_mapping.py`](coordinate_mapping.py) | Reference point matching and coordinate mapping (steps 4–5) |
| [`template_creation.py`](template_creation.py) | Template creation |
| [`point_localization.py`](point_localization.py) | Full pipeline for one image |
| [`hand_detection.py`](hand_detection.py) | Hand detection, which blocks a run while a hand is in view |

## Differences from the Paper

- **Rejection threshold.** We use $\tau = 0.1$ instead of 0.2 to reject circles, squares, and half-size objects more reliably. To use the value from the paper, change `REJECTION_THRESHOLD` in [`shape_matching.py`](shape_matching.py).
- **Robot integration.** The homography to real-world coordinates and the machine control are not included. All outputs are in image pixels.

## Limitations

- The camera height must stay close to the height used for template creation.
- The localization error increases for points far from any corner and for strongly stretched or wrinkled objects.
- A mirrored object may be accepted as a match.
- The object boundary may not be detected under very low illumination.

## Citing MUFF-TM

If you use MUFF-TM in your research, please cite the paper, not this repository:

```bibtex
@article{kahandawala2026mufftm,
  title   = {Vision incorporated {MUltichannel} {Feature} {Fusion} {Template} {Matching} ({MUFF-TM}) and real-time sub-pixel coordinate localization for {2D} textile surface in ultrasonic tacking systems},
  author  = {Kahandawala, Bimsara Sandaruwan and Nalmi, Rizma and Sodige, Buddhika Amila Kumara and Subasinghage, Kasun and Silva, Bhagya Nathali and Wijesinghe, Ruchire Eranga and Woo, Seong Tak},
  journal = {Results in Engineering},
  volume  = {31},
  pages   = {111491},
  year    = {2026},
  issn    = {2590-1230},
  doi     = {10.1016/j.rineng.2026.111491}
}
```

## License

Copyright © 2023-2026 The MUFF-TM Authors.

The code is released under the [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0-only). If you distribute software that includes this code, or let users interact with a modified version of it over a network, you must make the complete source code available to them under the same license.

The desktop application (`main.py`) depends on PyQt5, which is licensed separately under GPL v3 or a commercial license. If you distribute the application bundled with PyQt5, for example as an `.exe`, you must also comply with that license. The algorithm files do not depend on PyQt5.

The images in [`assets/`](assets), except `home_screen.png` and `synthetic_examples.jpg`, are Figures 1, 3, 5, 6, 8, and 13 of [Kahandawala et al. (2026)](https://doi.org/10.1016/j.rineng.2026.111491), © 2026 The Authors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). They were cropped from the article and resized.

## Acknowledgements

This work was funded by the National Research Foundation of Korea (NRF) grant funded by the Korea government (MSIT) (No. RS-2023-00273459), and partially supported by the Sri Lanka Institute of Information Technology under grants OR/RG/2026/21, OR/RG/2026/02, OR/RG/2026/07 and OR/RG/2026/11.

This project builds on [OpenCV](https://opencv.org/), [NumPy](https://numpy.org/), [PyQt5](https://www.riverbankcomputing.com/software/pyqt/), and [MediaPipe](https://github.com/google-ai-edge/mediapipe).

## Contact

For questions and bug reports, please open an [issue](https://github.com/BimsaraS99/muff-template-matching/issues).
