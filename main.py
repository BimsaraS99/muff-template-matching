from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QApplication, QMainWindow, QSlider, QLineEdit, QMessageBox, QComboBox, QLabel, QFrame
from PyQt5.uic import loadUi
import sys
import cv2
import os
import Input_positions_OOP as Input_positions
import Output_positions_OOP as Output_positions
import Fabrics_Detection_NEW as Fabrics_Detection
import Hand_Detection_Model


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(flags=Qt.FramelessWindowHint)
        loadUi('UI-UX/ui files/home_page.ui', self)

        self.input_window = None
        self.output_window = None
        self.newStyle.clicked.connect(self.input_positions)
        self.oldStyle.clicked.connect(self.output_positions)
        self.quit.clicked.connect(self.close)

    def input_positions(self):
        self.input_window = InputWindow()
        self.input_window.show()

    def output_positions(self):
        self.output_window = OutputWindow()
        self.output_window.show()


class InputWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loadUi('UI-UX/ui files/input_positions.ui', self)
        #self.closeEvent = self.onClose_input_positions

        self.cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(50)

        self.last_frame = None
        self.last_frame_copy = None
        self.last_frame_original = None
        self.check_click = False
        self.binary_check = False
        self.thresh_hold_check = False
        self.image_processing_steps = [0, 0, 0, 0, []]
        # filip state of the image, color, threshold value, contour area, area list
        self.select_object_counter = 0
        self.fabric_area = 0

        self.capture_image.clicked.connect(self.closeEvent)
        self.select_positions.clicked.connect(self.select_tagging_positions)
        self.object_plus.clicked.connect(self.select_object_plus)
        self.object_minus.clicked.connect(self.select_object_minus)
        self.change_thresh.clicked.connect(self.threshold_changed)

        self.horizontalSlider.setRange(0, 10000)
        self.horizontalSlider.setValue(0)
        self.horizontalSlider.valueChanged.connect(self.threshold_value_update)

        self.dilated_change.setRange(0, 5)
        self.dilated_change.setValue(0)
        self.dilated_change.valueChanged.connect(self.dilated_value_update)

        self.eroded_change.setRange(0, 5)
        self.eroded_change.setValue(0)
        self.eroded_change.valueChanged.connect(self.eroded_value_update)

        self.threshold_value = 0
        self.dilated_value = 0
        self.eroded_value = 0
        self.text_box = QLineEdit()

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret and not self.check_click:
            self.last_frame = self.last_frame_original = frame
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = QImage(frame, frame.shape[1], frame.shape[0], QImage.Format_RGB888)
            self.image_label.setPixmap(QPixmap.fromImage(img))
            self.image_label.setScaledContents(True)

    def threshold_value_update(self, value):
        if self.check_click:
            self.thresh_value.setText(f'{value}')
            self.threshold_value = value
        else:
            self.horizontalSlider.setValue(0)
            QMessageBox.critical(self, "Error", "Capture the image first !!!")

    def dilated_value_update(self, value):
        if self.check_click:
            self.dilated_value = value
        else:
            self.dilated_change.setValue(0)
            QMessageBox.critical(self, "Error", "Capture the image first !!!")

    def eroded_value_update(self, value):
        if self.check_click:
            self.eroded_value = value
        else:
            self.eroded_change.setValue(0)
            QMessageBox.critical(self, "Error", "Capture the image first !!!")

    def closeEvent(self, event):
        self.check_click = True
        self.timer.stop()
        self.cap.release()
        cv2.destroyAllWindows()

    def threshold_changed(self):
        if self.check_click:
            try:
                self.threshold_value = int(float(self.thresh_value.text()))
            except:
                self.horizontalSlider.setValue(0)
                QMessageBox.critical(self, "Error", "Something Wrong !!!")
                self.thresh_value.setText(f'{0}')
                self.threshold_value = 0
                return None

            self.image_processing_steps[0] = self.dilated_value
            self.image_processing_steps[1] = self.eroded_value
            self.image_processing_steps[2] = self.threshold_value

            threshold_image = self.detect_largest_contour()
            threshold = cv2.cvtColor(threshold_image, cv2.COLOR_BGR2RGB)
            threshold = cv2.resize(threshold, (1280, 720), interpolation=cv2.INTER_LINEAR)
            img = QImage(threshold, threshold.shape[1], threshold.shape[0],
                         QImage.Format_RGB888)
            self.image_label.setPixmap(QPixmap.fromImage(img))
        else:
            self.horizontalSlider.setValue(0)
            QMessageBox.critical(self, "Error", "Capture the image first !!!")

        return None

    def detect_largest_contour(self):
        image = self.last_frame.copy()
        threshold_image = Fabrics_Detection.find_largest_contours(
            image, self.threshold_value, self.dilated_value, self.eroded_value)
        contours, _ = cv2.findContours(threshold_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        largest = sorted(contours, key=cv2.contourArea, reverse=True)
        contours = largest[:10]
        contour_areas = [cv2.contourArea(contour) for contour in contours]

        if len(contours):
            selected_contour = contours[self.select_object_counter]
            self.fabric_area = cv2.contourArea(selected_contour)
            self.image_processing_steps[3] = self.fabric_area
            self.image_processing_steps[4] = contour_areas
            cv2.drawContours(image, [selected_contour], 0, (0, 255, 0), 2)
            self.thresh_hold_check = True
        else:
            QMessageBox.critical(self, "Error", "No objects detected !  ")

        return image

    def select_tagging_positions(self):
        if self.thresh_hold_check:
            if self.save_name.text():
                text = self.save_name.text()
                state = Input_positions.input_positions_main_function(
                    self.last_frame_original,
                    text,  # save_name
                    self.image_processing_steps[2],  # threshold value
                    self.image_processing_steps[1],  # eroded
                    self.image_processing_steps[0],  # dilated
                    self.image_processing_steps[3],  # fabric area
                    self.image_processing_steps[4]   # fabric area list
                )
                if state:
                    QMessageBox.information(self, "Done", "New style saved !  ")
                else:
                    QMessageBox.critical(self, "Error", "Already exist style name !  ")
            else:
                QMessageBox.critical(self, "Error", "Enter style name !  ")
        else:
            QMessageBox.critical(self, "Error", "Please adjust threshold value!  ")

    def select_object_plus(self):
        if self.select_object_counter < 5:
            self.select_object_counter += 1
            self.threshold_changed()

    def select_object_minus(self):
        if self.select_object_counter > 0:
            self.select_object_counter -= 1
            self.threshold_changed()

    def onClose_input_positions(self, event):
        reply = QMessageBox.question(self, 'Confirmation', 'Are you sure you want to close the application?',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.cap.release()
                self.timer.stop()
                event.accept()
            except:
                pass
        else:
            event.ignore()


class OutputWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loadUi('UI-UX/ui files/output_positions.ui', self)
        self.closeEvent = self.onClose_output_positions

        self.cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(50)

        self.last_frame = None
        self.selected_style = None

        self.file_location = "./saving_information/"
        self.file_names = self.get_style_names()
        self.style_list.addItems(self.file_names)

        self.choose_style.clicked.connect(self.style_choose)
        self.show_tag_points.clicked.connect(self.show_points)
        self.start_tagging.clicked.connect(self.start_tagging_process)

        self.hand_detection_model = Hand_Detection_Model.HandDetector()
        self.hand_detected_flag = False
        self.flag_last = False
        self.frame_window = self.findChild(QLabel, 'real_time_images')

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            self.last_frame = frame
            self.hand_detected_flag, frame_hand_detected = self.hand_detection_model.detect_hands(frame)
            frame_hand_detected = cv2.cvtColor(frame_hand_detected, cv2.COLOR_BGR2RGB)
            img = QImage(frame_hand_detected, frame.shape[1], frame.shape[0], QImage.Format_RGB888)
            self.real_time_images.setPixmap(QPixmap.fromImage(img))
            self.real_time_images.setScaledContents(True)

    def closeEvent(self, event):
        self.timer.stop()
        self.cap.release()
        cv2.destroyAllWindows()

    def start_video_feed(self):
        self.timer.start(50)

    def get_style_names(self):
        folder_names = []
        os.makedirs(self.file_location, exist_ok=True)
        for entry in os.scandir(self.file_location):
            if entry.is_dir():
                folder_names.append(entry.name)
        return folder_names

    def style_choose(self):
        self.selected_style = self.style_list.currentText()
        pixmap = QPixmap(f"{self.file_location}{self.selected_style}/fabric_image.jpg")
        self.ref_image.setPixmap(pixmap)  # Set the pixmap on the label
        self.ref_image.setScaledContents(True)

    def show_points(self):  # f"./saving_information/{fabric_name}/positions.txt"
        coordinates = []
        if self.selected_style:
            with open(f"{self.file_location}{self.selected_style}/positions.txt", 'r') as f:
                lines = f.readlines()
                for line in lines:
                    x, y = map(int, line.strip()[1:-1].split(','))
                    coordinates.append((x, y))

            fab_img = cv2.imread(f"{self.file_location}{self.selected_style}/fabric_image.jpg")
            height, width, _ = fab_img.shape
            center_x, center_y = int(width / 2), int(height / 2)
            for (x, y) in coordinates:
                cv2.circle(fab_img, (x + center_x, center_y - y), 2, (0, 0, 255), -1)
                cv2.circle(fab_img, (x + center_x, center_y - y), 5, (0, 255, 0), +2)

            cv2.imshow("Fabric with Tagging Positions", fab_img)
            cv2.waitKey(0)
        else:
            QMessageBox.critical(self, "Error", "Choose Style!  ")

    def start_tagging_process(self):
        if not self.selected_style:
            QMessageBox.critical(self, "Error", "Choose Style!  ")
            return
        if self.last_frame is None:
            QMessageBox.critical(self, "Error", "No camera image!  ")
            return
        if self.hand_detected_flag:
            QMessageBox.critical(self, "Error", "Hand Detected! Remove Your hand !")
            return

        self.timer.stop()
        frame = self.last_frame.copy()
        try:
            result_image, fabrics = Output_positions.output_positions_main_function(self.selected_style, frame)
            if fabrics:
                self.save_results(frame, result_image, fabrics)
        except Exception as error:
            QMessageBox.critical(self, "Error", f"Could not process the image: {error}")
            self.start_video_feed()
            return

        if not fabrics:
            QMessageBox.warning(self, "Not found", "No fabric matching this style was found.")
            self.start_video_feed()
            return

        self.real_time_images.setPixmap(QPixmap(f"{self.file_location}{self.selected_style}/final_fabric_image.jpg"))
        self.real_time_images.setScaledContents(True)
        QTimer.singleShot(5000, self.start_video_feed)

    def save_results(self, frame, result_image, fabrics):
        # every run goes into the next numbered folder: ./Data/1, ./Data/2, ...
        data_folder = "./Data"
        os.makedirs(data_folder, exist_ok=True)
        numbers = [int(name) for name in os.listdir(data_folder) if name.isdigit()]
        run_folder = os.path.join(data_folder, str(max(numbers, default=0) + 1))
        os.makedirs(run_folder)

        cv2.imwrite(os.path.join(run_folder, "fabric_image.jpg"), frame)
        cv2.imwrite(os.path.join(run_folder, "final_fabric_image.jpg"), result_image)
        with open(os.path.join(run_folder, "coordinates.txt"), 'w') as f:
            f.write("fabric, point, x, y\n")
            for fabric_number, points in enumerate(fabrics, start=1):
                for point_number, (x, y) in enumerate(points, start=1):
                    f.write(f"{fabric_number}, {point_number}, {x:.2f}, {y:.2f}\n")

        cv2.imwrite(f"{self.file_location}{self.selected_style}/final_fabric_image.jpg", result_image)

    def onClose_output_positions(self, event):
        reply = QMessageBox.question(self, 'Confirmation', 'Are you sure you want to close the application?',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.cap.release()
                self.timer.stop()
                event.accept()
            except:
                pass
        else:
            event.ignore()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
