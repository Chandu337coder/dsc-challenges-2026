import hashlib
import numpy as np

# ==============================================================================
# RECRUIT IDENTIFIER
# ==============================================================================

STUDENT_USN = "01FE25BCS384"


def get_student_seed(usn: str) -> int:
    """Generates a deterministic integer seed from a student USN."""
    h = hashlib.md5(usn.strip().upper().encode("utf-8")).hexdigest()
    return int(h[:8], 16) % 100000


def euclidean_distance_loop(a: np.ndarray, b: np.ndarray) -> float:
    """Computes Euclidean distance using pure Python loops."""
    assert len(a) == len(b), "Arrays must be of identical length"

    total = 0.0

    for i in range(len(a)):
        diff = a[i] - b[i]
        total += diff * diff

    return float(total ** 0.5)


def euclidean_distance_vectorized(a: np.ndarray, b: np.ndarray) -> float:
    """
    Computes Euclidean distance using vectorized NumPy operations.
    """
    a = np.asarray(a)
    b = np.asarray(b)

    assert a.shape == b.shape, "Arrays must have identical shapes"

    return float(np.linalg.norm(a - b))


def pairwise_distance_matrix(X: np.ndarray) -> np.ndarray:
    """
    Computes all pairwise Euclidean distances between N points
    in D dimensions using NumPy broadcasting.
    """
    X = np.asarray(X)

    diff = X[:, np.newaxis, :] - X[np.newaxis, :, :]

    distances = np.sqrt(np.sum(diff ** 2, axis=2))

    return distances


def fit_ols(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    Computes Ordinary Least Squares regression weights.

    Uses the pseudo-inverse for numerical stability.
    """
    X = np.asarray(X)
    y = np.asarray(y).reshape(-1)

    theta = np.linalg.pinv(X) @ y

    return theta