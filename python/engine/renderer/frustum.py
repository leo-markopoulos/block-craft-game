from dataclasses import dataclass
import numpy as np

@dataclass
class Frustum:
    planes: np.ndarray

    def __init__(self):
        self.planes = np.zeros((6, 4), dtype=np.float32)

    def update(self, projection_matrix: np.ndarray, view_matrix: np.ndarray):
        # Combine the projection and view matrices to create the frustum matrix
        clip_matrix = np.dot(projection_matrix, view_matrix)

        # Extract the planes from the clip matrix
        self.planes[0] = clip_matrix[3] + clip_matrix[0]  # Left
        self.planes[1] = clip_matrix[3] - clip_matrix[0]  # Right
        self.planes[2] = clip_matrix[3] + clip_matrix[1]  # Bottom
        self.planes[3] = clip_matrix[3] - clip_matrix[1]  # Top
        self.planes[4] = clip_matrix[3] + clip_matrix[2]  # Near
        self.planes[5] = clip_matrix[3] - clip_matrix[2]  # Far

        # Normalize the planes
        for i in range(6):
            norm = np.linalg.norm(self.planes[i, :3])
            if norm > 0:
                self.planes[i] /= norm

    def is_box_in_frustum(self, min_point: np.ndarray, max_point: np.ndarray) -> bool:
        for plane in self.planes:
            # Check if the box is in the frustum
            if (np.dot(plane[:3], min_point) + plane[3] > 0) and (np.dot(plane[:3], max_point) + plane[3] > 0):
                continue
            return False
        return True

    def is_sphere_in_frustum(self, center: np.ndarray, radius: float) -> bool:
        for plane in self.planes:
            if np.dot(plane[:3], center) + plane[3] < -radius:
                return False
        return True