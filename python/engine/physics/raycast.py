from typing import Tuple, Optional
import numpy as np

class Raycast:
    def __init__(self, origin: np.ndarray, direction: np.ndarray):
        self.origin = origin
        self.direction = direction / np.linalg.norm(direction)  # Normalize direction

    def intersect_block(self, block_min: np.ndarray, block_max: np.ndarray) -> Optional[Tuple[np.ndarray, np.ndarray]]:
        """
        Check for intersection with an axis-aligned bounding box (AABB) defined by block_min and block_max.
        Returns the intersection point and the normal of the face hit, or None if there is no intersection.
        """
        t_min = (block_min - self.origin) / self.direction
        t_max = (block_max - self.origin) / self.direction

        t1 = np.minimum(t_min, t_max)
        t2 = np.maximum(t_min, t_max)

        t_near = np.max(t1)
        t_far = np.min(t2)

        if t_near > t_far or t_far < 0:
            return None  # No intersection

        intersection_point = self.origin + t_near * self.direction
        normal = self.get_normal(t_near, t1, t2)

        return intersection_point, normal

    def get_normal(self, t_near: float, t1: np.ndarray, t2: np.ndarray) -> np.ndarray:
        """
        Determine the normal of the face hit based on the intersection parameters.
        """
        if t_near == t1[0]:
            return np.array([-1, 0, 0])  # Hit the left face
        elif t_near == t2[0]:
            return np.array([1, 0, 0])   # Hit the right face
        elif t_near == t1[1]:
            return np.array([0, -1, 0])  # Hit the bottom face
        elif t_near == t2[1]:
            return np.array([0, 1, 0])   # Hit the top face
        elif t_near == t1[2]:
            return np.array([0, 0, -1])  # Hit the back face
        elif t_near == t2[2]:
            return np.array([0, 0, 1])   # Hit the front face

        return np.array([0, 0, 0])  # Default normal (should not reach here)