FastUploady

FastUploady is a high-performance, asynchronous cloud file-upload and workspace management backend built with FastAPI, RustFS (S3-compatible object storage), Redis, and JWT authentication.
Designed for speed, security, and scalability, FastUploady isolates user workspaces, enforces strict file-validation rules using binary magic-byte inspection, and eliminates local disk bottlenecks by streaming files directly to object storage.

Key Features

• Isolated User Workspaces: Seamless user registration and login flow giving each client dedicated, authenticated access to their own workspace.
• S3-Compatible Object Storage (RustFS): Files are stored directly in RustFS virtual buckets via boto3 rather than local server disk, ensuring stateless scalability.
• Presigned URLs for Large Files: Generates time-limited presigned URLs for direct large-file uploads and downloads, offloading heavy bandwidth from the FastAPI server.
• Strict File Validation (python-magic): Validates actual file MIME types via binary magic-byte inspection (preventing spoofed file extensions) alongside strict file-size limits.
• Stateless JWT Auth + Redis Token Blacklisting: Implements short-lived Access Tokens and Refresh Tokens. On logout, active access tokens are blacklisted in Redis with automatic TTL expiration—preventing stolen tokens from being reused while minimizing database lookups.
• Fully Asynchronous Architecture: Built on async FastAPI endpoints and non-blocking I/O so multiple clients can upload, authenticate, and manage files concurrently without blocking the event loop.

System Architecture

Show Code
Download diagram SVG

Project Structure

Show Code
Download diagram SVG

Tech Stack

• Backend Framework: Python 3.12+, FastAPI, Uvicorn (Async)
• Object Storage: RustFS (S3-compatible storage), Boto3
• Authentication & Security: JWT (Access & Refresh Tokens), Redis (Token Blacklisting & Caching), python-magic
• Containerization: Docker & Docker Compose
• Frontend: Next.js (in active development)

Getting Started


Prerequisites

• Docker & Docker Compose
• Python 3.11+ (if running locally outside Docker)
• libmagic system library (required by python-magic)

1. Clone the Repository

bash
git clone https://github.com/Mohamed-Youssef-Masmoudi/FastUploady.git
cd FastUploady
Use code with caution.

2. Configure Environment Variables

Copy the example environment file and update the credentials:
bash
cp .env.example .env
Use code with caution.
env
# JWT Configuration
SECRET_KEY=your_super_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis Configuration
REDIS_URL=redis://redis:6379/0

# RustFS (S3) Configuration
RUSTFS_ENDPOINT=http://rustfs:9000
RUSTFS_ACCESS_KEY=your_rustfs_access_key
RUSTFS_SECRET_KEY=your_rustfs_secret_key
RUSTFS_BUCKET_NAME=fastuploady-bucket
Use code with caution.

3. Run Locally or with Docker

If running locally with Uvicorn:
bash
uvicorn main:app --reload
Use code with caution.
Or using Docker Compose:
bash
docker-compose up --build -d
Use code with caution.
Once running, open the interactive API documentation at:
• Swagger UI: http://localhost:8000/docs
• ReDoc: http://localhost:8000/redoc

Core API Endpoints


Method	Endpoint	Description	Auth Required
POST
	/auth/register	Register a new user and initialize workspace	No
POST
	/auth/login	Authenticate user and return Access + Refresh JWTs	No
POST
	/auth/refresh	Issue a new Access Token using a valid Refresh Token	No
POST
	/auth/logout	Blacklist current Access Token in Redis until expiration	Yes
POST
	/files/upload	Validate MIME (python-magic) & size, upload to RustFS	Yes
GET
	/files/presigned-url	Generate temporary presigned URL for large files	Yes
GET
	/files/	List all files in the authenticated user's workspace	Yes
DELETE
	/files/{file_id}	Remove file from RustFS and workspace metadata	Yes

Core API EndpointsExport to Sheets

Security & Performance Highlights

• Zero Extension Spoofing: Relying on filename extensions (.pdf, .png) is unsafe. FastUploady inspects the file header bytes via python-magic before allowing storage.
• Reduced Database Load: User sessions are validated cryptographically via JWT, and revoked tokens are checked in-memory via Redis (O(1) lookup) rather than hitting the primary database on every request.
• Automatic Cleanup: Blacklisted JWTs in Redis are stored with a TTL matching the token's remaining lifetime, keeping memory usage minimal.
