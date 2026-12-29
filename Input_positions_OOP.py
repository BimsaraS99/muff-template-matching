import os
import cv2
import numpy as np
import Fabrics_Detection_NEW as Fabrics_Detection

CROP_SCALE = 1.2  # crop side = 1.2 x diameter of the smallest enclosing circle (Eq. 1)


def build_template(contour, image_shape):
    """
    Template image construction (paper Section 2.2).

    Returns the binary template matrix (fabric = 1, background = 0) and the pixel of the
    full image that lies at the template centre, which is the origin of the tacking points.
    """
    _, radius = cv2.minEnclosingCircle(contour)
    size = round(CROP_SCALE * 2 * radius)
    centroid = Fabrics_Detection.contour_centroid(contour)
    mask = Fabrics_Detection.contour_mask(contour, image_shape)
    template = Fabrics_Detection.crop_square(mask, centroid, size) // 255

    return template, centroid


def input_positions_main_function(img, fabric_name, thresh_value, eroded, dilated, fabric_area, fabric_area_list):
    folder = f'./saving_information/{fabric_name}'
    if os.path.exists(folder):
        return False

    image = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_LINEAR)
    thresh_img = Fabrics_Detection.find_largest_contours(image, thresh_value, dilated, eroded)
    contours, _ = cv2.findContours(thresh_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    fabric = contours[fabric_area_list.index(fabric_area)]  # the object selected in the window

    preview = image.copy()
    x, y, w, h = cv2.boundingRect(fabric)
    cv2.rectangle(preview, (x, y), (x + w, y + h), (0, 0, 255), 2)
    cv2.imshow('Detected fabric', preview)
    cv2.waitKey(0)

    template, centroid = build_template(fabric, image.shape)
    size = template.shape[0]
    center = size // 2
    fabric_image = Fabrics_Detection.crop_square(image, centroid, size)

    os.makedirs(folder)
    np.save(f'{folder}/template.npy', template)
    cv2.imwrite(f'{folder}/fabric_image.jpg', fabric_image)
    with open(f'{folder}/filters.txt', 'w') as f:
        f.write(f'{thresh_value}, {dilated}, {eroded}')
    with open(f'{folder}/positions.txt', 'w') as f:
        f.write('')

    def on_mouse_click(event, x, y, flags, param):
        # tacking points are stored relative to the template centre, with y pointing up
        if event == cv2.EVENT_LBUTTONDOWN and 0 <= x < size and 0 <= y < size and template[y, x]:
            with open(f'{folder}/positions.txt', 'a') as f:
                f.write(f'{(x - center, center - y)}\n')
            cv2.circle(fabric_image, (x, y), 2, (0, 0, 0), -1)
            cv2.imshow('Tagging positions input', fabric_image)

    cv2.imshow('Tagging positions input', fabric_image)
    cv2.setMouseCallback('Tagging positions input', on_mouse_click)
    cv2.waitKey(0)

    return True
