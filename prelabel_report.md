# Day20 – Pre-label Evaluation Report

## 1. Model and Environment

- Model: SAM2.1 Hiera Tiny
- Method: Prompt-based video segmentation and tracking
- GPU: NVIDIA Tesla T4
- Input clip: c01
- Input frames: 20
- Resolution: 1280x720
- Tested class: traffic_light
- Prompted object: 1

## 2. Processing Results

- Frames processed: 20/20
- Masks generated: 20
- Output: c01_sam2_masks.zip
- Mask format: PNG (binary masks)
- Tracking direction: Reverse (frame 19 to frame 0)

## 3. Evaluation Status

- Prompted object tracks: 1
- Keep: Not yet evaluated in CVAT
- Edit: Not yet evaluated in CVAT
- Delete: Not yet evaluated in CVAT
- Missed objects: Not evaluated
- ID switches: Not independently verified
- Manual visual spot-check: 5 frames (0, 5, 10, 15, 19)

## 4. Limitations

SAM2.1 was used with a manually supplied prompt. It does not automatically
detect or classify the five road-element classes.

This experiment evaluates propagation of one prompted traffic-light object,
not automatic detection performance across the entire clip.

The generated masks were converted into a draft XML containing one
traffic_light track with 20 bounding boxes. This XML is for group review,
not a complete or final CVAT annotation export.

The traffic_light attributes must be checked by a human annotator.

## 5. Output

- c01_sam2_masks.zip
- 20 PNG masks, frame_000.png to frame_019.png
- submission/cvat_export/c01_sam2_prelabel_review.xml
