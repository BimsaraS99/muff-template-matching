<div align="center">

# MUFF-TM

### Multichannel Feature Fusion Template Matching for Textiles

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
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.11-5C3EE8.svg?logo=opencv&logoColor=white)](https://opencv.org/)

[**Paper**](https://doi.org/10.1016/j.rineng.2026.111491) |
[**Installation**](#installation) |
[**Usage**](#usage) |
[**Results**](#results) |
[**Citation**](#citation)

<img src="assets/detection_result.jpg" width="62%" alt="Two fabric pieces found with their tacking points, and one unrelated object rejected">

<em>(a) Camera image. (b) MUFF-TM finds both fabric pieces, places every tacking point, and rejects the other object.</em>

</div>

## Overview

MUFF-TM finds fabric pieces in a camera image and marks where each one must be tacked.
You show it one piece and click the tacking points once. It then finds every matching piece, at any rotation, and moves the points onto it, even when the fabric is slightly stretched or bent.

- **No training.** One image of the fabric is enough. No dataset, no labels, no GPU.
- **Works on the shape, not the print.** Plain, patterned and textured fabrics are handled the same way.
- **Several pieces at once.** Every matching piece in the image is found, and other objects are rejected.
- **Handles deformation.** Each point is rebuilt from its nearest matched corner, so it follows the fabric.
- **Desktop app included.** Add a style, choose it, and get the coordinates.

<details>
<summary><b>Abstract</b></summary>

Temporary stitches are essential in apparel manufacturing as they temporarily secure fabric pieces to prevent misalignment during machine sewing and ensure high-quality results. Manual ultrasonic tacking machines were introduced to enhance the precision of this process; however, the necessity for expert operators remains a major constraint. This work introduces a real-time system for ultrasonic tacking machines that combines vision-guided single-modal MUltichannel Feature Fusion Template Matching (MUFF-TM) to autonomously identify and align tacking points on textiles with sub-pixel spatial accuracy. To overcome the limitations of classic feature-based algorithms on smooth and deformable fabrics, the proposed method utilizes macro-contour extraction and equidistant boundary sampling rather than relying on unstable local textures. Experimental results demonstrate that MUFF-TM achieves a 100% target detection rate with a highly stable Mean Absolute Error (MAE) of under 5 pixels across various dynamic conditions, including changes in orientation, illumination, scale, and non-rigid deformation. By significantly outperforming traditional algorithms (SIFT, SURF, and ORB) in spatial precision, the developed software interface offers a robust, versatile, and scalable solution for advancing automated precision in the apparel industry.

</details>

<p align="center">
  <img src="assets/system_overview.jpg" width="85%" alt="Manual tacking, the MUFF-TM algorithm, and the automated tacking machine">
  <br>
  <em>The complete system in the paper. This repository contains the vision part (d): the algorithm and its app.<br>Camera-to-robot mapping and machine control are not included.</em>
</p>

## Updates

- **2026/12**: Code updated with the MUFF-TM algorithm and desktop app.
- **2026/06/10**: The paper is available online in [Results in Engineering](https://doi.org/10.1016/j.rineng.2026.111491) (open access).

## Results

> [!NOTE]
> These are the results published in the paper. The code here is an updated implementation (see [Differences from the paper](#differences-from-the-paper)), and the tables have not been measured again with it.

**Comparison with feature-based methods** (Table 6 of the paper). 220 test images, 1280 × 720. MAE is the mean absolute error in pixels.

| Method | Orientation<br>misses / MAE | Illumination<br>misses / MAE | Multiple pieces<br>misses / MAE | Scale<br>misses / MAE | Deformation<br>misses / MAE | Average<br>detection rate |
| :-- | :-: | :-: | :-: | :-: | :-: | :-: |
| **MUFF-TM** | **0 / 2.45** | **0 / 2.72** | **0 / 2.74** | **0 / 2.17** | **0 / 4.68** | **100%** |
| SIFT | 0 / 244.64 | 21 / 187.27 | 96 / 384.88 | 9 / 365.54 | 6 / 168.06 | 75.5% |
| SURF | 36 / 248.85 | 39 / 244.74 | 99 / 345.90 | 30 / 357.26 | 12 / 278.24 | 48% |
| ORB | 51 / 339.39 | 63 / 2076.2 | 108 / 414.79 | 48 / 573.35 | 27 / 484.02 | 23.8% |

<details>
<summary><b>MUFF-TM in every test condition</b> (Table 5 of the paper)</summary>

| Condition | Level | Images | Points found | Missed | MAE (px) | RMSE (px) | STD (px) |
| :-- | :-- | :-: | :-: | :-: | :-: | :-: | :-: |
| Orientation | 0° | 20 | 60 | 0 | 2.14 | 2.38 | 1.06 |
| | 30° | 20 | 60 | 0 | 2.29 | 2.52 | 1.04 |
| | 60° | 20 | 60 | 0 | 2.37 | 2.69 | 1.26 |
| | 180° | 20 | 60 | 0 | 2.99 | 3.53 | 1.88 |
| Illumination | 10 lux | 20 | 60 | 0 | 1.94 | 2.19 | 1.02 |
| | 20 lux | 20 | 60 | 0 | 2.80 | 3.26 | 1.68 |
| | 30 lux | 20 | 60 | 0 | 3.40 | 5.17 | 3.89 |
| Multiple pieces | 2 pieces | 9 | 54 | 0 | 2.37 | 2.97 | 1.79 |
| | 3 pieces | 11 | 99 | 0 | 2.96 | 3.94 | 2.59 |
| Scale | 1.2× | 20 | 60 | 0 | 2.32 | 2.70 | 1.38 |
| | 0.85× | 20 | 60 | 0 | 2.02 | 2.36 | 1.21 |
| Deformation | 5–10% | 13 | 39 | 0 | 4.49 | 6.60 | 4.84 |
| | 11–15% | 7 | 21 | 0 | 5.05 | 7.49 | 5.53 |

</details>

<details>
<summary><b>Side-by-side images</b>: SIFT, ORB, SURF and MUFF-TM</summary>

<p align="center">
  <img src="assets/comparison.jpg" width="70%" alt="SIFT, ORB, SURF and MUFF-TM under deformation, low light, multiple pieces and scaling">
</p>

</details>

<details>
<summary><b>Fabric types used in the tests</b></summary>

<p align="center">
  <img src="assets/fabric_samples.jpg" width="50%" alt="Plain, simple patterned, complex patterned and textured fabric samples">
  <br>
  <em>(a) Plain. (b) Simple pattern. (c) Complex pattern. (d) Complex texture.</em>
</p>

</details>

## Installation

You need **Windows**, **Python 3.10 or 3.11**, and a USB camera or webcam.

```shell
git clone https://github.com/BimsaraS99/muff-template-matching.git
cd muff-template-matching

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

The app opens **camera 1**, usually an external USB camera. To use a built-in webcam, change `cv2.VideoCapture(1, cv2.CAP_DSHOW)` to `cv2.VideoCapture(0, cv2.CAP_DSHOW)` in both places in [`main.py`](main.py).

## Usage

```shell
python main.py
```

<p align="center">
  <img src="assets/home_screen.png" width="60%" alt="MUFF-TM home screen">
</p>

Mount the camera so it looks straight down, and keep it at the same height for both steps. Use a plain background that contrasts with the fabric.

### 1. Add a style (once per fabric shape)

1. Click **Add New Style**, place the fabric under the camera, and click **CAPTURE IMAGE**.
2. Move the threshold slider (try 200–300 first) and click **CHANGE THRESHOLD** until the green outline follows the fabric edge.
3. Type a style name and click **SELECT TAGGING POSITIONS**.
4. Check the preview and press any key. Click each tacking point on the fabric, then press any key to finish.

### 2. Find the tacking points

1. Click **Select Style**, pick the style, and click **CHOOSE STYLE**.
2. Place one or more pieces under the camera, at any angle, and take your hands out of view.
3. Click **FIND TAGGING POSITIONS**.

Each run is saved in `Data/<run number>/`: the camera image, the marked image, and `coordinates.txt` with the points in pixels of the 1280 × 720 image:

```text
fabric, point, x, y
1, 1, 961.14, 362.73
1, 2, 738.38, 376.21
1, 3, 487.34, 420.25
```

### Use it from Python

With a saved style, you can run the algorithm on any image without the app:

```python
import cv2
from Output_positions_OOP import output_positions_main_function

image = cv2.imread("table.jpg")
result, fabrics = output_positions_main_function("my_style", image)

for number, points in enumerate(fabrics, start=1):
    print(f"Fabric {number}: {points}")  # [(x, y), ...] in pixels of the 1280 x 720 image

cv2.imwrite("result.jpg", result)
```

## How it works

**1. Extract the shape.** Scharr edges are computed separately on the red, green and blue channels and joined with a bitwise OR. An edge that is visible in only one channel is still kept. The outline is then filled to give a clean binary shape.

<p align="center">
  <img src="assets/shape_extraction.jpg" width="75%" alt="Shape extraction: colour channels, edge detection, bitwise OR, noise filtering, binary mask">
</p>

**2. Find the rotation.** The shape is cropped around its centroid and rotated in 1° steps. The angle $\beta$ with the smallest XOR difference $D$ from the template $T$ is the orientation:

$$D(\theta) = \sum_{x,y} T(x,y) \oplus R_\theta(x,y), \qquad \beta = \arg\min_\theta D(\theta)$$

**3. Reject other objects.** An object is ignored when $D(\beta) / m^2 > \tau$, where $m$ is the side of the template in pixels.

**4. Match reference points.** Harris corners are matched between the template and the piece. A quadrant without a corner uses the point where its 45° diagonal crosses the outline, so smooth shapes work too.

<p align="center">
  <img src="assets/reference_points.jpg" width="65%" alt="Corner points C1 to C4 and boundary points B1 and B2 on the template and on a deformed target">
  <br>
  <em>Matched reference points on (a) the template and (b) a deformed piece. C: corners. B: diagonal points.</em>
</p>

**5. Move the tacking points.** Each tacking point is rebuilt from its nearest reference point with the cosine rule, then rotated by $\beta$ back into the camera image.

| File | Role |
| :-- | :-- |
| [`main.py`](main.py) | Desktop app |
| [`Fabrics_Detection_NEW.py`](Fabrics_Detection_NEW.py) | Shape extraction (step 1) |
| [`Tacking_Position_Class.py`](Tacking_Position_Class.py) | Rotation search and rejection (steps 2–3) |
| [`coordinate_adjestment.py`](coordinate_adjestment.py) | Reference points and point mapping (steps 4–5) |
| [`Input_positions_OOP.py`](Input_positions_OOP.py) | Saves a new style |
| [`Output_positions_OOP.py`](Output_positions_OOP.py) | Runs the full pipeline on an image |
| [`Hand_Detection_Model.py`](Hand_Detection_Model.py) | Blocks a run while a hand is in view |

## Differences from the paper

- **Rejection threshold:** $\tau = 0.1$ instead of 0.2, which rejects circles, squares and half-size pieces more reliably. Change `REJECTION_THRESHOLD` in [`Tacking_Position_Class.py`](Tacking_Position_Class.py) to use the paper's value.
- **Eq. 8** is implemented as $D / (m \times m) > \tau$.
- **Eq. 14** is implemented with a plus sign: $y' = f \sin\alpha + (a \sin\gamma)\cos\alpha$.
- **Robot part:** the homography to real-world coordinates and the machine control are not included. The output is in image pixels.

## Limitations

- The camera height must stay close to the one used when the style was added.
- Tacking points far from any corner, and strongly stretched or wrinkled fabric, are less accurate.
- A mirrored (flipped) piece can still be accepted as a match.
- In very low light, the fabric edge may not be found.

## Citation

If you use this code or the ideas in the paper, please cite:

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

- **Code:** open source under the [MIT License](LICENSE). You may use, change, share and sell it, as long as you keep the copyright and license notice.
- **PyQt5:** the desktop app (`main.py`) uses PyQt5, which has its own license (GPL v3 or commercial). If you distribute the app bundled with PyQt5, for example as an `.exe`, you must also follow that license. The algorithm files do not use PyQt5.
- **Paper figures:** the images in [`assets/`](assets), except `home_screen.png`, are Figures 1, 3, 5, 6, 8 and 13 of [Kahandawala et al. (2026)](https://doi.org/10.1016/j.rineng.2026.111491), © 2026 The Authors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). They were cropped from the article and resized.

## Acknowledgements

This work was funded by the National Research Foundation of Korea (NRF) grant funded by the Korea government (MSIT) (No. RS-2023-00273459), and partially supported by the Sri Lanka Institute of Information Technology under grants OR/RG/2026/21, OR/RG/2026/02, OR/RG/2026/07 and OR/RG/2026/11.

The code uses [OpenCV](https://opencv.org/), [NumPy](https://numpy.org/), [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) and [MediaPipe](https://github.com/google-ai-edge/mediapipe).

## Contact

For questions and bug reports, please open an [issue](https://github.com/BimsaraS99/muff-template-matching/issues).
