"""
API Examples for NeuroImaging Platform
This file contains example requests and responses for all API endpoints.
"""

import requests
from typing import Optional

BASE_URL = "http://localhost:8000"

# =============================================================================
# AUTHENTICATION ENDPOINTS
# =============================================================================

def register_user(username: str, email: str, password: str, full_name: str):
    """Register a new user."""
    url = f"{BASE_URL}/auth/register"
    
    payload = {
        "username": username,
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    response = requests.post(url, json=payload)
    
    if response.status_code == 201:
        return {
            "status": "success",
            "message": response.json()["message"],
            "user": response.json()["user"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def login(username: str, password: str):
    """Login and get access/refresh tokens."""
    url = f"{BASE_URL}/auth/login"
    
    payload = {
        "username": username,
        "password": password
    }
    
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        data = response.json()
        return {
            "status": "success",
            "access_token": data["access_token"],
            "refresh_token": data["refresh_token"],
            "token_type": data["token_type"],
            "user": data["user"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def refresh_token(refresh_token: str):
    """Refresh access token using refresh token."""
    url = f"{BASE_URL}/auth/refresh"
    
    headers = {
        "Authorization": f"Bearer {refresh_token}"
    }
    
    response = requests.post(url, headers=headers)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "access_token": response.json()["access_token"],
            "token_type": response.json()["token_type"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def logout(refresh_token: str):
    """Logout and invalidate refresh token."""
    url = f"{BASE_URL}/auth/logout"
    
    headers = {
        "Authorization": f"Bearer {refresh_token}"
    }
    
    response = requests.post(url, headers=headers)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "message": response.json()["message"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


# =============================================================================
# STUDIES ENDPOINTS
# =============================================================================

def create_study(
    name: str,
    description: str,
    access_token: str,
    status: Optional[str] = "PLANNING"
):
    """Create a new study."""
    url = f"{BASE_URL}/studies"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "name": name,
        "description": description,
        "status": status
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 201:
        return {
            "status": "success",
            "study": response.json()["study"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def get_study(study_id: int, access_token: str):
    """Get study details by ID."""
    url = f"{BASE_URL}/studies/{study_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "study": response.json()["study"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def update_study(
    study_id: int,
    name: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    access_token: str
):
    """Update study details."""
    url = f"{BASE_URL}/studies/{study_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "name": name,
        "description": description,
        "status": status
    }
    
    response = requests.put(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "study": response.json()["study"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def delete_study(study_id: int, access_token: str):
    """Delete a study."""
    url = f"{BASE_URL}/studies/{study_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.delete(url, headers=headers)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "message": response.json()["message"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


# =============================================================================
# PROCESSING JOBS ENDPOINTS
# =============================================================================

def create_job(
    study_id: int,
    algorithm: str,
    access_token: str,
    input_file: Optional[str] = None,
    parameters: Optional[dict] = None
):
    """Create a new processing job."""
    url = f"{BASE_URL}/jobs"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "study_id": study_id,
        "algorithm": algorithm,
        "input_file": input_file,
        "parameters": parameters
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 201:
        return {
            "status": "success",
            "job": response.json()["job"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def get_job(job_id: int, access_token: str):
    """Get job details by ID."""
    url = f"{BASE_URL}/jobs/{job_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "job": response.json()["job"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def cancel_job(job_id: int, access_token: str):
    """Cancel a processing job."""
    url = f"{BASE_URL}/jobs/{job_id}/cancel"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.post(url, headers=headers)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "message": response.json()["message"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


# =============================================================================
# FILES ENDPOINTS
# =============================================================================

def upload_file(file, study_id: Optional[int] = None):
    """Upload a neuroimaging file."""
    url = f"{BASE_URL}/files/upload"
    
    headers = {
        "study_id": study_id
    }
    
    files = {
        "file": file
    }
    
    response = requests.post(url, files=files, headers=headers)
    
    if response.status_code == 201:
        return {
            "status": "success",
            "file": response.json()
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def download_file(filename: str):
    """Download a file."""
    url = f"{BASE_URL}/files/download/{filename}"
    
    response = requests.get(url)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "file": response.content
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def list_files():
    """List all uploaded files."""
    url = f"{BASE_URL}/files/list"
    
    response = requests.get(url)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "files": response.json()["files"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


def delete_file(filename: str):
    """Delete a file."""
    url = f"{BASE_URL}/files/delete/{filename}"
    
    response = requests.delete(url)
    
    if response.status_code == 200:
        return {
            "status": "success",
            "message": response.json()["message"]
        }
    else:
        return {
            "status": "error",
            "message": response.json()["detail"]
        }


# =============================================================================
# EXAMPLE USAGE
# =============================================================================

if __name__ == "__main__":
    # Example: Register a user
    # response = register_user(
    #     username="doctor1",
    #     email="doctor@example.com",
    #     password="securepassword123",
    #     full_name="Dr. John Doe"
    # )
    # print(response)
    
    # Example: Login
    # response = login(
    #     username="doctor1",
    #     password="securepassword123"
    # )
    # access_token = response["access_token"]
    # print(response)
    
    # Example: Create a study
    # response = create_study(
    #     name="Study 1",
    #     description="First study",
    #     access_token=access_token
    # )
    # study_id = response["study"]["id"]
    # print(response)
    
    # Example: Create a job
    # response = create_job(
    #     study_id=study_id,
    #     algorithm="segmentation",
    #     access_token=access_token,
    #     parameters={"threshold": 0.5}
    # )
    # job_id = response["job"]["id"]
    # print(response)
    
    # Example: Upload a file
    # with open("sample.nii.gz", "rb") as f:
    #     response = upload_file(
    #         file=f,
    #         study_id=study_id
    #     )
    # print(response)
    
    # Example: Get job status
    # response = get_job(
    #     job_id=job_id,
    #     access_token=access_token
    # )
    # print(response)
