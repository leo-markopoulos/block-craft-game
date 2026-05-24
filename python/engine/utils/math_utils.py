from typing import Tuple
import numpy as np

def clamp(value: float, min_value: float, max_value: float) -> float:
    """Clamp a value between a minimum and maximum."""
    return max(min_value, min(value, max_value))

def lerp(start: float, end: float, t: float) -> float:
    """Linearly interpolate between start and end by t."""
    return start + (end - start) * t

def normalize(vector: np.ndarray) -> np.ndarray:
    """Normalize a 3D vector."""
    norm = np.linalg.norm(vector)
    if norm == 0:
        return vector
    return vector / norm

def cross_product(v1: np.ndarray, v2: np.ndarray) -> np.ndarray:
    """Calculate the cross product of two 3D vectors."""
    return np.cross(v1, v2)

def dot_product(v1: np.ndarray, v2: np.ndarray) -> float:
    """Calculate the dot product of two 3D vectors."""
    return np.dot(v1, v2)

def distance(point1: np.ndarray, point2: np.ndarray) -> float:
    """Calculate the distance between two points in 3D space."""
    return np.linalg.norm(point1 - point2)

def angle_between(v1: np.ndarray, v2: np.ndarray) -> float:
    """Calculate the angle in radians between two vectors."""
    v1_norm = normalize(v1)
    v2_norm = normalize(v2)
    return np.arccos(clamp(dot_product(v1_norm, v2_norm), -1.0, 1.0))

def to_radians(degrees: float) -> float:
    """Convert degrees to radians."""
    return degrees * (np.pi / 180.0)

def to_degrees(radians: float) -> float:
    """Convert radians to degrees."""
    return radians * (180.0 / np.pi)

def rotate_vector(vector: np.ndarray, angle: float, axis: np.ndarray) -> np.ndarray:
    """Rotate a vector around a given axis by a specified angle."""
    axis = normalize(axis)
    cos_angle = np.cos(angle)
    sin_angle = np.sin(angle)
    return (cos_angle * vector +
            sin_angle * np.cross(axis, vector) +
            (1 - cos_angle) * dot_product(axis, vector) * axis)