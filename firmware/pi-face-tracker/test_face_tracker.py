#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("face_tracker.py")
spec = importlib.util.spec_from_file_location("face_tracker", MODULE_PATH)
assert spec is not None and spec.loader is not None
face_tracker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(face_tracker)


class FaceTrackerFormatTest(unittest.TestCase):
    def test_payload_shape(self) -> None:
        raw = face_tracker.face_payload(640, 480, [], now_ms=1234)
        self.assertEqual(json.loads(raw), {"v": 1, "t": 1234, "frame": {"w": 640, "h": 480}, "faces": []})

    def test_normalized_box_uses_box_center_and_size(self) -> None:
        face = face_tracker.normalized_box(256, 156.8, 115.2, 115.2, 640, 480, 0.93)
        self.assertEqual(face, {"x": 0.49, "y": 0.4467, "w": 0.18, "h": 0.24, "score": 0.93})

    def test_normalized_box_clamps_edges(self) -> None:
        face = face_tracker.normalized_box(500, 400, 1000, 1000, 640, 480, 2)
        self.assertEqual(face, {"x": 1.0, "y": 1.0, "w": 1.0, "h": 1.0, "score": 1.0})

    def test_haar_score_is_bounded(self) -> None:
        self.assertGreaterEqual(face_tracker.haar_score(-100), 0.0)
        self.assertLessEqual(face_tracker.haar_score(100), 1.0)

    def test_haar_score_uses_level_weight(self) -> None:
        self.assertAlmostEqual(face_tracker.haar_score(2.0), 0.7)

    def test_haar_score_marks_missing_weight_unscored(self) -> None:
        self.assertEqual(face_tracker.haar_score(None), 0.0)
        self.assertEqual(face_tracker.haar_score(0.0), 0.0)

    def test_low_confidence_unmatched_detection_is_suppressed(self) -> None:
        tracks = []
        lamp = {"x": 60.0, "y": 270.0, "w": 95.0, "h": 130.0, "score": 0.65}
        self.assertEqual(face_tracker.update_face_tracks(tracks, [lamp]), [])
        self.assertEqual(tracks, [])

    def test_high_confidence_detection_acquires_track(self) -> None:
        tracks = []
        face = {"x": 300.0, "y": 150.0, "w": 90.0, "h": 120.0, "score": 0.82}
        self.assertEqual(face_tracker.update_face_tracks(tracks, [face]), [face])
        self.assertEqual(len(tracks), 1)
        self.assertEqual(tracks[0]["misses"], 0)

    def test_low_confidence_detection_continues_nearby_track(self) -> None:
        tracks = []
        face = {"x": 300.0, "y": 150.0, "w": 90.0, "h": 120.0, "score": 0.82}
        face_tracker.update_face_tracks(tracks, [face])
        continued = {"x": 306.0, "y": 153.0, "w": 92.0, "h": 121.0, "score": 0.55}
        self.assertEqual(face_tracker.update_face_tracks(tracks, [continued]), [continued])

    def test_low_confidence_far_false_positive_does_not_continue_track(self) -> None:
        tracks = []
        face = {"x": 300.0, "y": 150.0, "w": 90.0, "h": 120.0, "score": 0.82}
        face_tracker.update_face_tracks(tracks, [face])
        lamp = {"x": 60.0, "y": 270.0, "w": 95.0, "h": 130.0, "score": 0.65}
        self.assertEqual(face_tracker.update_face_tracks(tracks, [lamp]), [])


    def test_matching_prefers_continuing_two_faces_over_best_single_pair(self) -> None:
        track_a = {"x": 0.0, "y": 0.0, "w": 10.0, "h": 10.0, "score": 0.9, "name": "a"}
        track_b = {"x": 20.0, "y": 0.0, "w": 10.0, "h": 10.0, "score": 0.9, "name": "b"}
        first = {"x": 1.0, "y": 0.0, "w": 10.0, "h": 10.0, "score": 0.5, "name": "first"}
        second = {"x": 2.0, "y": 0.0, "w": 10.0, "h": 10.0, "score": 0.5, "name": "second"}
        tracks = [track_a, track_b]
        compatible = {("first", "a"), ("first", "b"), ("second", "a")}
        costs = {("first", "a"): 0.0, ("first", "b"): 0.1, ("second", "a"): 0.05}
        original_same_face = face_tracker.same_face
        original_match_cost = face_tracker.match_cost
        try:
            face_tracker.same_face = lambda detection, track: (detection["name"], track["name"]) in compatible
            face_tracker.match_cost = lambda detection, track: costs[(detection["name"], track["name"])]
            output = face_tracker.update_face_tracks(tracks, [first, second])
        finally:
            face_tracker.same_face = original_same_face
            face_tracker.match_cost = original_match_cost
        self.assertEqual(output, [first, second])

    def test_missed_frame_is_empty_and_later_detection_can_reacquire_track(self) -> None:
        tracks = []
        face = {"x": 300.0, "y": 150.0, "w": 90.0, "h": 120.0, "score": 0.82}
        face_tracker.update_face_tracks(tracks, [face])
        self.assertEqual(face_tracker.update_face_tracks(tracks, []), [])
        continued = {"x": 310.0, "y": 154.0, "w": 91.0, "h": 122.0, "score": 0.52}
        self.assertEqual(face_tracker.update_face_tracks(tracks, [continued]), [continued])


if __name__ == "__main__":
    unittest.main()
