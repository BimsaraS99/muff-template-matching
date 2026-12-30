import cv2
import mediapipe as mp

class HandDetector:
    def __init__(self, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )

    def detect_hands(self, image):
        results = self.hands.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                bbox_cords = self.calculate_bounding_box(hand_landmarks.landmark, image)
                cv2.rectangle(image, (int(bbox_cords[0]), int(bbox_cords[1])),
                              (int(bbox_cords[2]), int(bbox_cords[3])), (0, 255, 0), 4)

                cv2.putText(image, 'Hand', (int(bbox_cords[0]), int(bbox_cords[1]) - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            return True, image
        else:
            return False, image

    def calculate_bounding_box(self, landmarks, image):
        h, w, _ = image.shape
        x_min, x_max, y_min, y_max = w, 0, h, 0
        for landmark in landmarks:
            x, y = int(landmark.x * w), int(landmark.y * h)
            x_min = min(x_min, x)
            x_max = max(x_max, x)
            y_min = min(y_min, y)
            y_max = max(y_max, y)

        return x_min, y_min, x_max, y_max
