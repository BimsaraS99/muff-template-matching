import cv2
import numpy as np
from Tacking_Position_Class import Tracking_Points_Finder
import Fabrics_Detection_NEW as Fabrics_Detection


def load_style(style_name):
    """Binary template matrix, tacking points and segmentation filters of a saved style."""
    folder = f"./saving_information/{style_name}"
    template = np.load(f"{folder}/template.npy")
    with open(f"{folder}/positions.txt", 'r') as file:
        coordinates = [tuple(map(int, line.strip()[1:-1].split(','))) for line in file if line.strip()]
    with open(f"{folder}/filters.txt", 'r') as file:
        filters = [int(value) for value in file.read().split(',')]

    return template, coordinates, filters


def draw_circles_on_image(img, coords):
    for x, y in coords:
        point = (round(x), round(y))
        cv2.circle(img, point, 2, (0, 0, 0), -1)
        cv2.circle(img, point, 4, (255, 255, 255), 2)
        cv2.circle(img, point, 10, (0, 0, 255), 2)

    return img


def output_positions_main_function(style_name, image):
    """
    Find every fabric piece that matches the style (paper Figure 4).

    Returns the image with the points drawn on it, and one list of (x, y) tacking points
    per accepted piece, in pixels of the 1280 x 720 image.
    """
    template, coordinates, filters = load_style(style_name)
    image = cv2.resize(image, (1280, 720), interpolation=cv2.INTER_LINEAR)

    thresh_img = Fabrics_Detection.find_largest_contours(image, filters[0], filters[1], filters[2])
    contours, _ = cv2.findContours(thresh_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    finder = Tracking_Points_Finder(template, coordinates)
    fabrics = []
    for contour in contours:
        points = finder.fabric_tracking_positions(contour, image.shape)
        if points is not None:
            fabrics.append(points)

    final_image = image.copy()
    for points in fabrics:
        draw_circles_on_image(final_image, points)

    return final_image, fabrics
