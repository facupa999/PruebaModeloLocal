# Celery Tasks for NeuroImaging Platform

## Overview

This directory contains Celery tasks for asynchronous image processing operations.

## Files

- **celery_app.py** - Celery application configuration
- **processing.py** - Main processing tasks
- **image_processing.py** - Image processing utilities (nibabel/SimpleITK integration)
- **__init__.py** - Package exports

## Available Tasks

### `process_image(job_id: int, **kwargs)`

Run a complete processing pipeline on a job.

**Parameters:**
- `job_id`: Processing job ID
- `kwargs.processing_params`: Processing parameters dict

**Usage:**
```python
# Start processing
result = process_image.delay(job_id)

# Get result
result.get()
```

### `normalize_job(job_id: int, method: str, **kwargs)`

Normalize image data.

**Methods:**
- `zscore`: Zero-mean normalization
- `minmax`: Scale to [0, 1]
- `percentile`: Scale using percentiles 2-98
- `int16`: Rescale to int16

**Parameters:**
- `job_id`: Processing job ID
- `method`: Normalization method

**Usage:**
```python
# Normalize with z-score
result = normalize_job.delay(job_id, method="zscore")
```

### `segment_job(job_id: int, method: str, threshold: float, **kwargs)`

Segment image data.

**Methods:**
- `threshold`: Simple thresholding
- `region_growing`: Region growing segmentation
- `random_walk`: Random walker segmentation

**Parameters:**
- `job_id`: Processing job ID
- `method`: Segmentation method
- `threshold`: Threshold value (0-1)

**Usage:**
```python
# Segment with thresholding
result = segment_job.delay(job_id, method="threshold", threshold=0.5)
```

### `filter_job(job_id: int, method: str, sigma: float, **kwargs)`

Apply filtering to image data.

**Methods:**
- `gaussian`: Gaussian smoothing
- `wiener`: Wiener filter
- `anisotropic_diffusion`: Anisotropic diffusion

**Parameters:**
- `job_id`: Processing job ID
- `method`: Filter type
- `sigma`: Sigma for gaussian filtering

**Usage:**
```python
# Apply gaussian filter
result = filter_job.delay(job_id, method="gaussian", sigma=1.0)
```

### `register_job(job_id: int, method: str, fixed_image: str, **kwargs)`

Register (align) images.

**Methods:**
- `rigid`: Rigid registration
- `affine`: Affine registration
- `nonrigid`: Non-linear registration

**Parameters:**
- `job_id`: Processing job ID
- `method`: Registration method
- `fixed_image`: Path to fixed/reference image

**Usage:**
```python
# Rigid registration
result = register_job.delay(
    job_id,
    method="rigid",
    fixed_image="/path/to/reference.nii.gz"
)
```

### `phantom_job(job_id: int, size: int, dim: int, **kwargs)`

Generate synthetic phantom data.

**Parameters:**
- `job_id`: Processing job ID
- `size`: Phantom size
- `dim`: Dimensionality (3 or 4)

**Usage:**
```python
# Generate 3D phantom
result = phantom_job.delay(job_id, size=10, dim=3)
```

## Processing Pipeline Example

```python
from app.tasks.processing import (
    process_image,
    normalize_job,
    segment_job,
    filter_job,
    register_job,
    phantom_job
)
import time

# Sequential processing
task1 = normalize_job.delay(job_id, method="zscore")
time.sleep(0.5)
task2 = segment_job.delay(job_id, method="threshold", threshold=0.5)
time.sleep(0.5)
task3 = filter_job.delay(job_id, method="gaussian", sigma=1.0)

# Get results
results = [task.get() for task in [task1, task2, task3]]
```

## Flower Monitoring

Monitor tasks at: `http://localhost:5555`

- View task progress
- Inspect task results
- Monitor worker status

## Error Handling

All tasks return a dict with:
- `success`: Boolean indicating success
- `job_id`: Job ID
- `status`: Job status
- `result_path`: Path to result (if successful)
- `error`: Error message (if failed)

## Dependencies

Install required packages:
```bash
pip install nibabel SimpleITK
```

Or use requirements.txt:
```bash
pip install -r requirements.txt
```

## Running Workers

```bash
# Single worker
celery -A app.tasks worker --loglevel=info -c 1 -Q default

# Multiple workers
celery -A app.tasks worker --loglevel=info -c 4 -Q default
```

## Celery Beat (Scheduled Tasks)

For scheduled processing:
```bash
celery -A app.tasks beat --loglevel=info
```

## API Endpoints

### Start Processing

```bash
POST /api/jobs/
Content-Type: application/json

{
  "study_id": 1,
  "priority": 5,
  "algorithm_version": "1.0.0",
  "parameters": {"method": "threshold"}
}
```

### Run Specific Algorithm

```bash
POST /api/jobs/{job_id}/normalize
POST /api/jobs/{job_id}/segment
POST /api/jobs/{job_id}/filter
POST /api/jobs/{job_id}/register
POST /api/jobs/{job_id}/phantom
```

### Get Job Status

```bash
GET /api/jobs/{job_id}/status
```

### Cancel Job

```bash
DELETE /api/jobs/{job_id}
```
