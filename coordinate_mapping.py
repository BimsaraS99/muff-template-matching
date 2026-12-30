"""
Deformation-compensated coordinate mapping (paper Section 2.3.3).

Points are (x, y) relative to the image centre, with y pointing up, as in Figure 5.
"""
import functools
import math
import cv2
import numpy as np

MATCH_DISTANCE = 50  # largest template-target distance (pixels) of a matched reference point

# Harris corner detection
MAX_CORNERS = 25
CORNER_MIN_DISTANCE = 20
CORNER_STRENGTH = 0.2   # weakest accepted corner, relative to a perfect 90 degree corner
CORNER_BLUR = 25        # removes the jagged segmentation edge, which would give false corners
HARRIS_BLOCK_SIZE = 25
HARRIS_K = 0.04


def to_centered(point, center):
    return float(point[0]) - center, center - float(point[1])


def distance_between_points(point1, point2):
    return math.hypot(point2[0] - point1[0], point2[1] - point1[1])


def harris_response(smooth):
    return cv2.cornerHarris(smooth, HARRIS_BLOCK_SIZE, 3, HARRIS_K)


@functools.lru_cache(maxsize=1)
def right_angle_response():
    """Harris response of a perfect 90 degree corner, the reference for CORNER_STRENGTH."""
    square = np.zeros((200, 200), dtype=np.uint8)
    square[100:, 100:] = 255
    smooth = cv2.GaussianBlur(square, (CORNER_BLUR, CORNER_BLUR), 0)
    return float(harris_response(smooth)[60:140, 60:140].max())


def find_corners(mask):
    """Harris corners of the shape, refined to sub-pixel positions. Smooth shapes give none."""
    smooth = cv2.GaussianBlur(mask, (CORNER_BLUR, CORNER_BLUR), 0)
    strongest = float(harris_response(smooth).max())
    weakest_accepted = CORNER_STRENGTH * right_angle_response()
    if strongest <= weakest_accepted:
        return []

    corners = cv2.goodFeaturesToTrack(
        smooth, MAX_CORNERS, weakest_accepted / strongest, CORNER_MIN_DISTANCE,
        blockSize=HARRIS_BLOCK_SIZE, useHarrisDetector=True, k=HARRIS_K)
    if corners is None:
        return []
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.01)
    corners = cv2.cornerSubPix(smooth, corners, (5, 5), (-1, -1), criteria)

    return [to_centered(corner, mask.shape[0] // 2) for corner in corners.reshape(-1, 2)]


def quadrant(point):
    """Quadrant number 1-4, as labelled in Figure 5."""
    x, y = point
    if y >= 0:
        return 1 if x >= 0 else 2
    return 3 if x < 0 else 4


def diagonal_intersection(mask, quadrant_number):
    """Outermost point where the 45 degree diagonal of a quadrant crosses the shape boundary."""
    center = mask.shape[0] // 2
    angle = math.radians(90 * quadrant_number - 45)
    radius = np.arange(center, dtype=np.float32)
    map_x = (center + radius * math.cos(angle)).astype(np.float32).reshape(1, -1)
    map_y = (center - radius * math.sin(angle)).astype(np.float32).reshape(1, -1)
    smooth = cv2.GaussianBlur(mask, (7, 7), 0)
    profile = cv2.remap(smooth, map_x, map_y, cv2.INTER_LINEAR).ravel().astype(float)

    inside = np.flatnonzero(profile >= 127.5)
    if inside.size == 0:
        return None
    r = float(inside[-1])
    if inside[-1] + 1 < center:  # interpolate the exact crossing between the two samples
        before, after = profile[inside[-1]], profile[inside[-1] + 1]
        r += (before - 127.5) / (before - after)

    return r * math.cos(angle), r * math.sin(angle)


def match_nearest(template_points, target_points):
    """One-to-one nearest-neighbour matching; pairs further apart than MATCH_DISTANCE are dropped."""
    candidates = sorted(
        (distance_between_points(p, q), i, j)
        for i, p in enumerate(template_points) for j, q in enumerate(target_points))
    pairs, used_template, used_target = [], set(), set()
    for distance, i, j in candidates:
        if distance > MATCH_DISTANCE:
            break
        if i not in used_template and j not in used_target:
            used_template.add(i)
            used_target.add(j)
            pairs.append((template_points[i], target_points[j]))

    return pairs


def find_reference_pairs(template, target):
    """
    Matched (template point, target point) pairs.

    Corners are used first. Every quadrant without a template corner gets the point
    where its diagonal crosses the boundary, found the same way on the target.
    """
    template_corners = find_corners(template)
    pairs = match_nearest(template_corners, find_corners(target))

    for number in {1, 2, 3, 4} - {quadrant(corner) for corner in template_corners}:
        point = diagonal_intersection(template, number)
        target_point = diagonal_intersection(target, number)
        if point and target_point and distance_between_points(point, target_point) <= MATCH_DISTANCE:
            pairs.append((point, target_point))

    return pairs


def map_point(point, template_ref, target_ref):
    """
    Rebuild a tacking point P from its reference point (Eq. 9-14).

    a and gamma describe P relative to the reference point C on the template (angle OCP).
    b and alpha are the polar coordinates of the matched reference point on the target.
    """
    a = distance_between_points(template_ref, point)
    b = math.hypot(*target_ref)
    alpha = math.atan2(target_ref[1], target_ref[0])
    gamma = (math.atan2(-template_ref[1], -template_ref[0])
             - math.atan2(point[1] - template_ref[1], point[0] - template_ref[0]))

    d_squared = a ** 2 + b ** 2 - 2 * a * b * math.cos(gamma)                 # Eq. 11
    f = math.sqrt(max(0.0, d_squared - (a * math.sin(gamma)) ** 2))           # Eq. 12
    if a * math.cos(gamma) > b:  # P lies beyond the origin: the square root lost the sign
        f = -f
    side = a * math.sin(gamma)

    # Eq. 13-14. Eq. 14 is printed with "-", but the perpendicular direction needs "+".
    x = f * math.cos(alpha) - side * math.sin(alpha)
    y = f * math.sin(alpha) + side * math.cos(alpha)

    return x, y


def rotate_point(point, angle_degrees):
    """Counter-clockwise rotation (Eq. 15)."""
    angle = math.radians(angle_degrees)
    x, y = point
    return x * math.cos(angle) - y * math.sin(angle), x * math.sin(angle) + y * math.cos(angle)


def adjust_coordinates(template, target, coordinates):
    """Map tacking points from the template onto the target (both binary, same orientation)."""
    pairs = find_reference_pairs(template, target)
    if not pairs:
        return [(float(x), float(y)) for x, y in coordinates]

    mapped = []
    for point in coordinates:
        template_ref, target_ref = min(pairs, key=lambda pair: distance_between_points(pair[0], point))
        mapped.append(map_point(point, template_ref, target_ref))

    return mapped
