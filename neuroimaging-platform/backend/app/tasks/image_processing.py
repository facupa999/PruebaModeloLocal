"""Image processing utilities with nibabel/SimpleITK integration."""
import os
import json
from datetime import datetime
from pathlib import Path
import numpy as np

try:
    import nibabel as nib
    from nibabel import Nifti1Image
    HAS_NIBABEL = True
except ImportError:
    HAS_NIBABEL = False

try:
    import SimpleITK as sitk
    HAS_SIMPLEITK = True
except ImportError:
    HAS_SIMPLEITK = False


def get_output_path(job_id: int, suffix: str = "") -> str:
    """Get output path for processing result."""
    output_dir = Path("./app/uploads/results")
    output_dir.mkdir(parents=True, exist_ok=True)
    return str(output_dir / f"{job_id}{suffix}.nii.gz")


class ProcessingError(Exception):
    """Exception for processing errors."""
    pass


def load_nifti(file_path: str) -> np.ndarray:
    """Load NIfTI file using nibabel."""
    if not HAS_NIBABEL:
        raise ProcessingError("nibabel is not installed. Install with: pip install nibabel")
    img = nib.load(file_path)
    return img.get_fdata()


def save_nifti(data: np.ndarray, file_path: str, header=None) -> str:
    """Save array to NIfTI file using nibabel."""
    if not HAS_NIBABEL:
        raise ProcessingError("nibabel is not installed.")

    if header is None:
        header = nib.Nifti1Image(data, np.eye(4))
    else:
        header = nib.Nifti1Image(data, header.get_dataaffine())

    nib.save(header, file_path)
    return file_path


def load_simpleitk(file_path: str) -> 'sitk.Image':
    """Load image using SimpleITK."""
    if not HAS_SIMPLEITK:
        raise ProcessingError("SimpleITK is not installed. Install with: pip install SimpleITK")
    return sitk.ReadImage(file_path)


def save_simpleitk(image: 'sitk.Image', file_path: str) -> str:
    """Save image using SimpleITK."""
    if not HAS_SIMPLEITK:
        raise ProcessingError("SimpleITK is not installed.")
    sitk.WriteImage(image, file_path)
    return file_path


def normalize_image(data: np.ndarray, method: str = "zscore") -> np.ndarray:
    """
    Normalize image data.

    Methods:
        - 'zscore': Zero-mean normalization (x - mean) / std
        - 'minmax': Scale to [0, 1]
        - 'percentile': Scale to [0, 1] using percentiles 2-98
        - 'int16': Rescale to int16 range

    Args:
        data: Image data array
        method: Normalization method

    Returns:
        Normalized image data
    """
    data = data.astype(np.float32)

    if method == "zscore":
        mean = np.mean(data)
        std = np.std(data)
        if std == 0:
            return data.copy()
        return (data - mean) / std

    elif method == "minmax":
        max_val = np.max(data)
        min_val = np.min(data)
        if max_val == min_val:
            return np.zeros_like(data)
        return (data - min_val) / (max_val - min_val)

    elif method == "percentile":
        p2 = np.percentile(data, 2)
        p98 = np.percentile(data, 98)
        if p98 == p2:
            return data.copy()
        return (data - p2) / (p98 - p2)

    elif method == "int16":
        return np.interp(data, [-1000, 4095], [0, 65535]).astype(np.int16)

    else:
        # Default: zero-mean
        return (data - np.mean(data)) / (np.std(data) + 1e-8)


def resample_image(image: np.ndarray, target_resolution: tuple = None,
                   target_size: tuple = None, interpolation: str = "linear") -> np.ndarray:
    """
    Resample image to target resolution or size.

    Args:
        image: Image data array
        target_resolution: Target voxel spacing (x, y, z)
        target_size: Target matrix size (nx, ny)
        interpolation: 'linear' or 'nearest'

    Returns:
        Resampled image data
    """
    if not HAS_SIMPLEITK:
        raise ProcessingError("SimpleITK is required for resampling.")

    # Create SimpleITK image
    spacing = [1, 1, 1] if len(image.shape) == 3 else [1, 1]
    sitk_img = sitk.GetImageFromArray(image)
    sitk_img.SetSpacing(spacing)

    if target_resolution:
        new_spacing = list(target_resolution)
        if len(new_spacing) == 2:
            new_spacing.insert(0, new_spacing[0])
        new_size = sitk.image_from_array(image).size
        new_size = [int(s / r) for s, r in zip(new_size, new_spacing)]
        new_img = sitk.Resample(sitk_img, new_size,
                                 sitk.Transform(),
                                 sitk.sitkLinear,
                                 sitk_img.GetCenter(),
                                 0)
    elif target_size:
        new_size = list(target_size)
        if len(target_size) == 2 and len(image.shape) == 3:
            new_size.insert(0, image.shape[2])
        new_spacing = sitk_img.spacing
        new_spacing = [s * t / s for s, t in zip(new_size, new_spacing)]
        new_img = sitk.Resample(sitk_img, new_size,
                                 sitk.Transform(),
                                 sitk.sitkLinear,
                                 sitk_img.GetCenter(),
                                 0)
    else:
        new_img = sitk_img

    return new_img.GetArrayFromImage()


def segment_tissue(data: np.ndarray, threshold: float = 0.5,
                   class_label: int = 1) -> np.ndarray:
    """
    Simple tissue segmentation using thresholding.

    Args:
        data: Image data
        threshold: Threshold for segmentation
        class_label: Label for segmented tissue

    Returns:
        Segmented image with class labels
    """
    # Convert to float32 for processing
    data = data.astype(np.float32)

    # Apply threshold
    segmented = np.zeros_like(data)
    segmented[data > threshold] = class_label

    return segmented


def compute_harmonica_reg(data: np.ndarray,
                          moving_img_path: str = None,
                          fixed_img_path: str = None,
                          warp_params_path: str = None) -> np.ndarray:
    """
    Compute registration using Harmonica (FSL).

    This is a placeholder - actual registration requires FSL installed.

    Args:
        data: Moving image data
        moving_img_path: Path to moving image
        fixed_img_path: Path to fixed image
        warp_params_path: Path to warp parameters

    Returns:
        Registered data (placeholder)
    """
    if not HAS_NIBABEL:
        raise ProcessingError("nibabel is required for registration.")

    # Placeholder: return original data
    # In production, use nibabel.resample_to_affine() or SimpleITK.Resample()
    return data.copy()


def compute_phantom(data: np.ndarray,
                    seed: int = 42,
                    scale: float = 1.0) -> np.ndarray:
    """
    Generate synthetic phantom data.

    Args:
        data: Base data
        seed: Random seed for reproducibility
        scale: Amplitude scaling

    Returns:
        Phantom data
    """
    np.random.seed(seed)
    noise = np.random.randn(*data.shape) * scale
    return data + noise


def save_json(job_id: int, step: str, params: dict) -> str:
    """Save processing parameters as JSON."""
    file_path = get_output_path(job_id, f"_{step}_params.json")
    with open(file_path, 'w') as f:
        json.dump(params, f, indent=2, default=str)
    return file_path


def load_json(file_path: str) -> dict:
    """Load JSON parameters."""
    if not os.path.exists(file_path):
        return {}
    with open(file_path, 'r') as f:
        return json.load(f)
