import cv2
import numpy as np
import Fabrics_Detection_NEW as Fabrics_Detection
from coordinate_adjestment import adjust_coordinates, rotate_point

# tau in Eq. 8. The paper uses 0.2, which also accepts circles, squares and half pieces.
REJECTION_THRESHOLD = 0.1


class Tracking_Points_Finder:
    """Finds the tacking points on one segmented object (paper Section 2.3)."""

    def __init__(self, template, coordinates):
        self.template = template * 255
        self.coordinates = coordinates
        self.size = template.shape[0]
        self.template_area = np.count_nonzero(template)

    def rotate_image(self, image, angle, interpolation):
        # clockwise, so that rotating the result by +angle (Eq. 15) goes back to the target
        center = (self.size // 2, self.size // 2)
        matrix = cv2.getRotationMatrix2D(center, -angle, 1.0)
        return cv2.warpAffine(image, matrix, (self.size, self.size), flags=interpolation)

    def find_orientation(self, target):
        """Angle beta with the smallest XOR difference, and that difference D (Eq. 6-7)."""
        differences = [
            cv2.countNonZero(cv2.bitwise_xor(self.rotate_image(target, angle, cv2.INTER_NEAREST), self.template))
            for angle in range(360)
        ]
        beta = int(np.argmin(differences))
        return beta, differences[beta]

    def is_rejected(self, difference):
        # Eq. 8. The paper prints (m x m) / D, which is inverted: it would reject perfect matches.
        return difference / (self.size * self.size) > REJECTION_THRESHOLD

    def fabric_tracking_positions(self, contour, image_shape):
        """Tacking points in full-image pixels (sub-pixel floats), or None if the shape is rejected."""
        centroid = Fabrics_Detection.contour_centroid(contour)
        if centroid is None:
            return None
        # D can never be smaller than the missing area, so tiny objects are rejected without the search
        if self.is_rejected(self.template_area - cv2.contourArea(contour)):
            return None

        mask = Fabrics_Detection.contour_mask(contour, image_shape)
        target = Fabrics_Detection.crop_square(mask, centroid, self.size)
        beta, difference = self.find_orientation(target)
        if self.is_rejected(difference):
            return None

        aligned_target = self.rotate_image(target, beta, cv2.INTER_LINEAR)
        mapped = adjust_coordinates(self.template, aligned_target, self.coordinates)

        points = []
        for point in mapped:
            x, y = rotate_point(point, beta)
            points.append((centroid[0] + x, centroid[1] - y))
        return points
