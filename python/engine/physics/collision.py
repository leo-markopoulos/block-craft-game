from dataclasses import dataclass
import numpy as np

@dataclass
class AABB:
    min: np.ndarray
    max: np.ndarray

    def intersects(self, other: 'AABB') -> bool:
        return (self.min[0] <= other.max[0] and self.max[0] >= other.min[0] and
                self.min[1] <= other.max[1] and self.max[1] >= other.min[1] and
                self.min[2] <= other.max[2] and self.max[2] >= other.min[2])

class Collision:
    @staticmethod
    def check_collision(a: AABB, b: AABB) -> bool:
        return a.intersects(b)

    @staticmethod
    def resolve_collision(a: AABB, b: AABB) -> np.ndarray:
        # Simple collision resolution by moving the first AABB out of the second
        overlap = np.zeros(3)
        for i in range(3):
            if a.max[i] > b.min[i] and a.min[i] < b.max[i]:
                if a.min[i] < b.min[i]:
                    overlap[i] = a.max[i] - b.min[i]
                else:
                    overlap[i] = b.max[i] - a.min[i]
        return overlap

    @staticmethod
    def is_point_inside_aabb(point: np.ndarray, aabb: AABB) -> bool:
        return (aabb.min[0] <= point[0] <= aabb.max[0] and
                aabb.min[1] <= point[1] <= aabb.max[1] and
                aabb.min[2] <= point[2] <= aabb.max[2])