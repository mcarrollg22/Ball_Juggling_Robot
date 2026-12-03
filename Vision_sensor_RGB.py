"""Estimate a colored ball's 3D center from /Plate_camera RGB frames."""

if __name__ == "__main__":
    print(f"RGB tracker startup | running {__file__}", flush=True)

import math
import time

import numpy as np

SENSOR_PATH = "/Vision_plate"

# Enter the measured diameters in millimeters, or leave None to enter them
# when the script starts.
BALL_DIAMETERS_MM = {
    "red": 100,
    "green": 50,
    "blue": 150,
}

MIN_CHANNEL = 30
MIN_COLOR_MARGIN = 15
MIN_DIAMETER_PX = 3
SHOW_PREVIEW = False # Change to TRUE for the live


def connected_blobs(mask):
    """Yield pixels in each 8-connected region, in (row, column) order."""
    remaining = set(zip(*np.nonzero(mask)))
    while remaining:
        pending = [remaining.pop()]
        blob = []
        while pending:
            row, col = pending.pop()
            blob.append((row, col))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    neighbor = (row + dy, col + dx)
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        pending.append(neighbor)
        yield np.asarray(blob)


def detect_ball(image):
    """Return the best visible ball and per-color detection diagnostics."""
    height, width = image.shape[:2]
    channels = image.astype(np.int16)
    best_detection = None
    best_area = 0
    diagnostics = []

    for index, color in enumerate(("red", "green", "blue")):
        primary = channels[:, :, index]
        other = np.maximum(
            channels[:, :, (index + 1) % 3],
            channels[:, :, (index + 2) % 3],
        )
        mask = (primary >= MIN_CHANNEL) & (primary - other >= MIN_COLOR_MARGIN)
        pixel_count = int(mask.sum())
        largest_blob = 0
        accepted = 0
        for blob in connected_blobs(mask):
            area = len(blob)
            largest_blob = max(largest_blob, area)
            if area < 5:
                continue
            bottom, left = blob.min(axis=0)
            top, right = blob.max(axis=0)
            if left == 0 or right == width - 1 or bottom == 0 or top == height - 1:
                continue
            span_x = right - left + 1
            span_y = top - bottom + 1
            if min(span_x, span_y) < MIN_DIAMETER_PX:
                continue
            if min(span_x, span_y) / max(span_x, span_y) < 0.55:
                continue
            if area / (span_x * span_y) < 0.35:
                continue

            accepted += 1
            if area > best_area:
                best_area = area
                best_detection = (
                    color, (left + right) / 2, (bottom + top) / 2,
                    (span_x + span_y) / 2,
                )
        diagnostics.append(
            f"{color}: {pixel_count} px, largest blob {largest_blob} px, "
            f"{accepted} usable"
        )

    return best_detection, " | ".join(diagnostics)


def estimate_camera_position(detection, resolution, focal_px, diameters_m):
    color, u, v, diameter_px = detection
    width, height = resolution
    z = focal_px * diameters_m[color] / diameter_px

    # Raw CoppeliaSim image rows run from bottom to top.
    # Sensor axes point left (+X), up (+Y), and forward (+Z).
    x = ((width - 1) / 2 - u) * z / focal_px
    y = (v - (height - 1) / 2) * z / focal_px
    return np.array([x, y, z])


def main():
    print("Loading the CoppeliaSim remote API client...", flush=True)
    import coppeliasim_zmqremoteapi_client as zmq

    print(f"Connecting to CoppeliaSim and looking for {SENSOR_PATH}...", flush=True)
    client = zmq.RemoteAPIClient(host="127.0.0.1", port=23000)
    print("Contacting the simulator on localhost:23001...", flush=True)
    sim = client.getObject("sim")
    print(f"Simulator responded. Looking up {SENSOR_PATH}...", flush=True)
    camera = sim.getObject(SENSOR_PATH)
    if not sim.getObjectInt32Param(camera, sim.visionintparam_perspective_operation):
        raise RuntimeError(f"Enable Perspective mode on {SENSOR_PATH} to estimate depth.")

    angle = sim.getObjectFloatParam(camera, sim.visionfloatparam_perspective_angle)
    diameters_m = {}
    preview = None
    last_notice = -math.inf
    print("Camera connected. Start the simulation. Press Ctrl+C to stop.", flush=True)
    if SHOW_PREVIEW:
        import matplotlib.pyplot as plt

    try:
        while True:
            raw, resolution = sim.getVisionSensorImg(camera, 0)
            width, height = resolution
            image = np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)
            detection, diagnostics = detect_ball(image)

            if SHOW_PREVIEW:
                if preview is None:
                    _, ax = plt.subplots()
                    preview = ax.imshow(image, origin="lower")
                    marker, = ax.plot([], [], "w+")
                    plt.show(block=False)
                preview.set_data(image)
                if detection is None:
                    marker.set_data([], [])
                    ax.set_title("No usable ball detected")
                else:
                    color, u, v, diameter_px = detection
                    marker.set_data([u], [v])
                    ax.set_title(f"{color.title()} ball | {diameter_px:.1f} px")
                if plt.fignum_exists(ax.figure.number):
                    plt.pause(0.001)

            if detection is None:
                now = time.monotonic()
                if now - last_notice >= 1:
                    print(
                        f"No usable ball in {width}x{height} frame "
                        f"(peak RGB value {image.max()}/255). {diagnostics}",
                        flush=True,
                    )
                    last_notice = now
            else:
                color = detection[0]
                # Store the pose before prompting because the scene can keep moving.
                transform = np.asarray(
                    sim.getObjectMatrix(camera, sim.handle_world)
                ).reshape(3, 4)
                if color not in diameters_m:
                    diameter_mm = BALL_DIAMETERS_MM[color]
                    if diameter_mm is None:
                        print(f"Detected {color} ball ({detection[3]:.1f} px).", flush=True)
                        diameter_mm = float(input(f"{color.title()} ball diameter (mm): "))
                    if not math.isfinite(diameter_mm) or diameter_mm <= 0:
                        raise ValueError(f"The {color} ball diameter must be positive and finite.")
                    diameters_m[color] = diameter_mm / 1000
                # CoppeliaSim applies the perspective angle to the larger dimension.
                focal_px = max(width, height) / (2 * math.tan(angle / 2))
                camera_xyz = estimate_camera_position(
                    detection, resolution, focal_px, diameters_m
                )
                world_xyz = transform[:, :3] @ camera_xyz + transform[:, 3]

                cx, cy, cz = camera_xyz
                wx, wy, wz = world_xyz
                #sim.setStringSignal("vision_ball_world_xyz", sim.packFloatTable(world_xyz.tolist()))
                radius_m = diameters_m[color] / 2.0
                payload = sim.packFloatTable([float(wx), float(wy), float(wz), radius_m])
                sim.setStringSignal("vision_ball_world_xyz", payload)
                
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
