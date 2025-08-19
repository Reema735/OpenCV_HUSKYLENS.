import cv2
import numpy as np
import argparse
from collections import namedtuple

ColorRange = namedtuple("ColorRange", "lower upper bgr name")

# HSV ranges for red (two ranges), green, blue.
# You may adjust based on your lighting conditions.
COLOR_RANGES = [
    ColorRange(np.array([0, 120, 70]),   np.array([10, 255, 255]), (0, 0, 255),   "RED"),
    ColorRange(np.array([170, 120, 70]), np.array([179, 255, 255]), (0, 0, 255),  "RED"),
    ColorRange(np.array([36, 100, 50]),  np.array([89, 255, 255]), (0, 255, 0),   "GREEN"),
    ColorRange(np.array([90, 100, 50]),  np.array([128, 255, 255]), (255, 0, 0),  "BLUE"),
]

def largest_contour(mask, min_area=800):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts: 
        return None
    cnt = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(cnt) < min_area:
        return None
    return cnt

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default 0)")
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError("Could not open camera index %d" % args.camera)

    print("Press 'q' to quit, 's' to save snapshot.png")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_out = frame.copy()
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # We'll combine detections per color name to avoid duplicate red boxes
        detections = {}

        for cr in COLOR_RANGES:
            mask = cv2.inRange(hsv, cr.lower, cr.upper)
            mask = cv2.medianBlur(mask, 5)
            kernel = np.ones((5,5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel)

            cnt = largest_contour(mask)
            if cnt is None:
                continue
            x, y, w, h = cv2.boundingRect(cnt)

            # Only keep the largest per color label
            if cr.name not in detections or w*h > detections[cr.name]["area"]:
                detections[cr.name] = {"rect": (x,y,w,h), "bgr": cr.bgr, "area": w*h}

        # Draw all detections
        for name, det in detections.items():
            x,y,w,h = det["rect"]
            color = det["bgr"]
            cv2.rectangle(frame_out, (x,y), (x+w, y+h), color, 2)
            cv2.putText(frame_out, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2, cv2.LINE_AA)

        cv2.imshow("Color Recognition (Reema)", frame_out)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        if key == ord('s'):
            cv2.imwrite("snapshot.png", frame_out)
            print("Saved snapshot.png")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
