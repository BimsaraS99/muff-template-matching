import cv2
import numpy as np


def find_largest_contours(image, threshold, dilated, eroded):
    """Binary mask (0/255) of every object in the image (paper Section 2.2, Figure 3)."""

    b, g, r = cv2.split(image)

    scharr_x_b = cv2.Scharr(b, cv2.CV_64F, 1, 0)
    scharr_y_b = cv2.Scharr(b, cv2.CV_64F, 0, 1)
    edges_b = cv2.magnitude(scharr_x_b, scharr_y_b)

    scharr_x_g = cv2.Scharr(g, cv2.CV_64F, 1, 0)
    scharr_y_g = cv2.Scharr(g, cv2.CV_64F, 0, 1)
    edges_g = cv2.magnitude(scharr_x_g, scharr_y_g)

    scharr_x_r = cv2.Scharr(r, cv2.CV_64F, 1, 0)
    scharr_y_r = cv2.Scharr(r, cv2.CV_64F, 0, 1)
    edges_r = cv2.magnitude(scharr_x_r, scharr_y_r)

    edges_b = (edges_b > threshold).astype(np.uint8)
    edges_g = (edges_g > threshold).astype(np.uint8)
    edges_r = (edges_r > threshold).astype(np.uint8)

    edges_combined = edges_b | edges_g | edges_r
    dilated_edges = cv2.dilate(edges_combined, None, iterations=dilated)
    eroded_edges = cv2.erode(dilated_edges, None, iterations=eroded)

    #cv2.imshow("Blue Edges", edges_b * 255)  # Multiply by 255 to display as white edges
    #cv2.imshow("Green Edges", edges_g * 255)
    #cv2.imshow("Red Edges", edges_r * 255)
    #cv2.imshow("Combined Edges", edges_combined * 255)

    contours, _ = cv2.findContours(eroded_edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    black_background = np.zeros_like(eroded_edges)

    if contours:
        cv2.drawContours(black_background, contours, -1, 255, thickness=cv2.FILLED)
        black_background = cv2.erode(black_background, np.ones((3, 3), np.uint8), iterations=3)
        #cv2.imshow("jfrjwe", black_background)
        return black_background
    else:
        return black_background


def contour_centroid(contour):
    """Centroid (x, y) of a contour in whole pixels, or None for an empty contour."""
    moments = cv2.moments(contour)
    if moments['m00'] == 0:
        return None
    return round(moments['m10'] / moments['m00']), round(moments['m01'] / moments['m00'])


def contour_mask(contour, shape):
    """Filled binary mask that contains only the given contour."""
    mask = np.zeros(shape[:2], dtype=np.uint8)
    cv2.drawContours(mask, [contour], 0, 255, thickness=cv2.FILLED)
    return mask


def crop_square(image, center, size):
    """Square crop with `center` at pixel (size // 2, size // 2) (Eq. 2-5). Outside the image is black."""
    padded = cv2.copyMakeBorder(image, size, size, size, size, cv2.BORDER_CONSTANT, value=0)
    x = center[0] - size // 2 + size
    y = center[1] - size // 2 + size
    return padded[y:y + size, x:x + size].copy()
