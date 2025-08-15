#!/usr/bin/env python3
"""
Optimized API Testing Suite

This test suite provides fast, responsive, and comprehensive testing of the LLM API.
Designed to be simple to understand while providing excellent performance and coverage.

Key Features:
- Concurrent testing for speed
- Smart retries for reliability
- Real-time progress reporting
- Simple configuration
- Comprehensive endpoint coverage
"""

import asyncio
import time
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from contextlib import asynccontextmanager

# HTTP client for making API requests
import httpx

# For running tests
import pytest

# Configure pytest for async tests
pytest_plugins = ['pytest_asyncio']

# ============================================================================
# CONFIGURATION - Simple settings that are easy to understand
# ============================================================================

@dataclass
class TestConfig:
    """Simple configuration for the test suite."""
    base_url: str = "http://localhost:8000"
    gpu_base_url: str = "http://localhost:8001"  # GPU service runs on port 8001
    timeout: float = 5.0  # Maximum time to wait for each request
    generation_timeout: float = 60.0  # Longer timeout for text generation
    cpu_generation_timeout: float = 180.0  # Much longer timeout for CPU-based generation
    gpu_generation_timeout: float = 30.0  # Timeout for GPU-based generation
    max_retries: int = 3   # How many times to retry failed requests
    concurrent_tests: int = 3  # How many tests to run at the same time (reduced for stability)
    connection_limit: int = 10  # Maximum number of connections to keep open
    skip_generation_on_cpu: bool = False  # Skip generation tests when running on CPU
    test_gpu_service: bool = False  # Whether to test GPU service as well

# Global configuration
config = TestConfig()

# ============================================================================
# TEST RESULTS - Track how well the tests perform
# ============================================================================

@dataclass
class TestResult:
    """Simple structure to store test results."""
    name: str
    success: bool
    duration: float
    error: Optional[str] = None
    response_data: Optional[Dict] = None

class TestSuite:
    """Manages the entire test suite with progress tracking."""

    def __init__(self):
        self.results: List[TestResult] = []
        self.start_time: Optional[float] = None
        self.client: Optional[httpx.AsyncClient] = None

    def add_result(self, result: TestResult):
        """Add a test result and show progress."""
        self.results.append(result)
        status = "✅ PASS" if result.success else "❌ FAIL"
        print(f"{status} {result.name} ({result.duration:.2f}s)")
        if result.error:
            print(f"   Error: {result.error}")

    def print_summary(self):
        """Show a simple summary of all test results."""
        if not self.results:
            print("No tests were run.")
            return

        total_time = time.time() - self.start_time if self.start_time else 0
        passed = sum(1 for r in self.results if r.success)
        failed = len(self.results) - passed

        print("\n" + "="*50)
        print("📊 TEST SUMMARY")
        print("="*50)
        print(f"Total Tests: {len(self.results)}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"⏱️  Total Time: {total_time:.2f}s")
        print(f"🚀 Average Time: {total_time/len(self.results):.2f}s per test")

        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.results:
                if not result.success:
                    print(f"  - {result.name}: {result.error}")

        print("="*50)

# Global test suite instance
test_suite = TestSuite()

# ============================================================================
# HTTP CLIENT MANAGEMENT - Efficient connection handling
# ============================================================================

@asynccontextmanager
async def get_client(timeout: Optional[float] = None):
    """Create and manage an HTTP client with connection pooling."""
    limits = httpx.Limits(
        max_connections=config.connection_limit,
        max_keepalive_connections=config.connection_limit
    )

    # Use provided timeout or default
    request_timeout = timeout or config.timeout

    async with httpx.AsyncClient(
        timeout=request_timeout,
        limits=limits,
        follow_redirects=True
    ) as client:
        yield client

async def make_request(client: httpx.AsyncClient, method: str, url: str,
                      **kwargs) -> httpx.Response:
    """
    Make an HTTP request with automatic retries.
    This handles temporary network issues gracefully.
    """
    last_error = None

    for attempt in range(config.max_retries):
        try:
            if method.upper() == "GET":
                response = await client.get(url, **kwargs)
            elif method.upper() == "POST":
                response = await client.post(url, **kwargs)
            else:
                raise ValueError(f"Unsupported method: {method}")

            return response

        except (httpx.ConnectError, httpx.TimeoutException) as e:
            last_error = e
            if attempt < config.max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"⚠️  Request failed, retrying in {wait_time}s... ({e})")
                await asyncio.sleep(wait_time)
            continue
        except Exception as e:
            raise e

    raise last_error

# ============================================================================
# TEST FUNCTIONS - Individual test cases
# ============================================================================

async def test_health_endpoint(client: httpx.AsyncClient) -> TestResult:
    """Test if the API is healthy and ready."""
    start_time = time.time()

    try:
        response = await make_request(client, "GET", f"{config.base_url}/health")

        if response.status_code == 200:
            data = response.json()
            required_fields = ["status", "model_ready", "device"]

            if all(field in data for field in required_fields):
                return TestResult(
                    name="Health Check",
                    success=True,
                    duration=time.time() - start_time,
                    response_data=data
                )
            else:
                return TestResult(
                    name="Health Check",
                    success=False,
                    duration=time.time() - start_time,
                    error=f"Missing required fields. Got: {list(data.keys())}"
                )
        else:
            return TestResult(
                name="Health Check",
                success=False,
                duration=time.time() - start_time,
                error=f"Expected 200, got {response.status_code}"
            )

    except Exception as e:
        return TestResult(
            name="Health Check",
            success=False,
            duration=time.time() - start_time,
            error=str(e)
        )

async def test_root_endpoint(client: httpx.AsyncClient) -> TestResult:
    """Test the main API endpoint."""
    start_time = time.time()

    try:
        response = await make_request(client, "GET", f"{config.base_url}/")

        if response.status_code == 200:
            data = response.json()
            if "message" in data and "endpoints" in data:
                return TestResult(
                    name="Root Endpoint",
                    success=True,
                    duration=time.time() - start_time,
                    response_data=data
                )
            else:
                return TestResult(
                    name="Root Endpoint",
                    success=False,
                    duration=time.time() - start_time,
                    error="Missing expected fields in response"
                )
        else:
            return TestResult(
                name="Root Endpoint",
                success=False,
                duration=time.time() - start_time,
                error=f"Expected 200, got {response.status_code}"
            )

    except Exception as e:
        return TestResult(
            name="Root Endpoint",
            success=False,
            duration=time.time() - start_time,
            error=str(e)
        )

async def test_model_info_endpoint(client: httpx.AsyncClient) -> TestResult:
    """Test the model information endpoint."""
    start_time = time.time()

    try:
        response = await make_request(client, "GET", f"{config.base_url}/model-info")

        if response.status_code == 200:
            data = response.json()
            required_fields = ["model_type", "device", "fine_tuned"]

            if all(field in data for field in required_fields):
                return TestResult(
                    name="Model Info",
                    success=True,
                    duration=time.time() - start_time,
                    response_data=data
                )
            else:
                return TestResult(
                    name="Model Info",
                    success=False,
                    duration=time.time() - start_time,
                    error=f"Missing required fields. Got: {list(data.keys())}"
                )
        else:
            return TestResult(
                name="Model Info",
                success=False,
                duration=time.time() - start_time,
                error=f"Expected 200, got {response.status_code}"
            )

    except Exception as e:
        return TestResult(
            name="Model Info",
            success=False,
            duration=time.time() - start_time,
            error=str(e)
        )

async def test_text_generation(client: httpx.AsyncClient,
                             prompt: str, max_length: int = 50) -> TestResult:
    """Test text generation with a specific prompt."""
    start_time = time.time()

    try:
        payload = {
            "prompt": prompt,
            "max_length": max_length,
            "temperature": 0.7
        }

        # Create a new client with longer timeout for generation requests
        async with get_client(timeout=config.generation_timeout) as gen_client:
            response = await make_request(
                gen_client, "POST", f"{config.base_url}/generate",
                json=payload
            )

        if response.status_code == 200:
            data = response.json()
            if "text" in data and "time_taken" in data:
                return TestResult(
                    name=f"Generate: '{prompt[:30]}...'",
                    success=True,
                    duration=time.time() - start_time,
                    response_data=data
                )
            else:
                return TestResult(
                    name=f"Generate: '{prompt[:30]}...'",
                    success=False,
                    duration=time.time() - start_time,
                    error="Missing text or time_taken in response"
                )
        else:
            return TestResult(
                name=f"Generate: '{prompt[:30]}...'",
                success=False,
                duration=time.time() - start_time,
                error=f"Expected 200, got {response.status_code}: {response.text}"
            )

    except httpx.TimeoutException:
        return TestResult(
            name=f"Generate: '{prompt[:30]}...'",
            success=False,
            duration=time.time() - start_time,
            error="Request timed out - model may be taking too long to generate"
        )
    except Exception as e:
        return TestResult(
            name=f"Generate: '{prompt[:30]}...'",
            success=False,
            duration=time.time() - start_time,
            error=str(e)
        )

async def test_invalid_requests(client: httpx.AsyncClient) -> TestResult:
    """Test how the API handles invalid requests."""
    start_time = time.time()

    try:
        # Test 1: Empty prompt
        response1 = await make_request(
            client, "POST", f"{config.base_url}/generate",
            json={"prompt": "", "max_length": 100}
        )

        # Test 2: Too long max_length
        response2 = await make_request(
            client, "POST", f"{config.base_url}/generate",
            json={"prompt": "Test", "max_length": 600}
        )

        # Both should return 422 (validation error)
        if response1.status_code == 422 and response2.status_code == 422:
            return TestResult(
                name="Invalid Request Handling",
                success=True,
                duration=time.time() - start_time,
                response_data={
                    "empty_prompt_status": response1.status_code,
                    "invalid_length_status": response2.status_code
                }
            )
        else:
            return TestResult(
                name="Invalid Request Handling",
                success=False,
                duration=time.time() - start_time,
                error=f"Expected 422 for both, got {response1.status_code} and {response2.status_code}"
            )

    except Exception as e:
        return TestResult(
            name="Invalid Request Handling",
            success=False,
            duration=time.time() - start_time,
            error=str(e)
        )

# ============================================================================
# TEXT GENERATION TEST RUNNER - Handle slow generation separately
# ============================================================================

async def run_text_generation_tests(base_url: str = None, service_name: str = "CPU"):
    """Run text generation tests separately with better error handling."""
    if base_url is None:
        base_url = config.base_url

    print(f"\n🎯 Running text generation tests for {service_name} service...")
    print("⚠️  These tests may take longer due to model processing time")
    print("-" * 50)

    # First, check if the model is ready for generation
    device_type = "unknown"
    try:
        async with get_client() as client:
            response = await client.get(f"{base_url}/model-info")
            if response.status_code == 200:
                model_info = response.json()
                device_type = model_info.get('device', 'unknown')
                print(f"📊 Model Info: {model_info['model_type']} on {device_type}")
                if device_type == 'cpu':
                    print("⚠️  Model is running on CPU - generation will be slower")
                    print("💡 Recommendation: Use GPU for faster text generation")
                    if config.skip_generation_on_cpu:
                        print("⏭️  Skipping generation tests on CPU (configured)")
                        result = TestResult(
                            name=f"Generate ({service_name}): 'Hi'",
                            success=True,
                            duration=0,
                            error="Skipped on CPU - use GPU for faster generation tests"
                        )
                        test_suite.add_result(result)
                        return [result]
            else:
                print("⚠️  Could not get model info")
    except Exception as e:
        print(f"⚠️  Error getting model info: {e}")

    # Determine timeout based on device and service
    if device_type == 'cpu':
        timeout = config.cpu_generation_timeout
    elif device_type == 'cuda':
        timeout = config.gpu_generation_timeout
    else:
        timeout = config.generation_timeout

    print(f"⏱️  Using timeout: {timeout}s for {device_type} device on {service_name} service")

    # Try just one simple generation test first
    print("\n🧪 Testing with a single, simple generation request...")
    try:
        async with get_client(timeout=timeout) as client:
            payload = {
                "prompt": f"Hello from {service_name} service!",
                "max_length": 15,
                "temperature": 0.8
            }
            print(f"📤 Sending request: {payload}")

            response = await client.post(f"{base_url}/generate", json=payload)
            print(f"📥 Response status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                print(f"✅ Generation successful! Time taken: {data.get('time_taken', 'unknown')}s")
                result = TestResult(
                    name=f"Generate ({service_name}): '{payload['prompt'][:30]}...'",
                    success=True,
                    duration=data.get('time_taken', 0),
                    response_data=data
                )
                test_suite.add_result(result)
                return [result]
            else:
                print(f"❌ Generation failed: {response.text}")
                result = TestResult(
                    name=f"Generate ({service_name}): '{payload['prompt'][:30]}...'",
                    success=False,
                    duration=0,
                    error=f"HTTP {response.status_code}: {response.text}"
                )
                test_suite.add_result(result)
                return [result]

    except httpx.TimeoutException:
        print(f"⏰ Generation timed out after {timeout} seconds")
        if device_type == 'cpu':
            print("💡 This is expected when running on CPU - the model is working but slow")
            print("💡 Consider using GPU or increasing timeout for CPU testing")
        result = TestResult(
            name=f"Generate ({service_name}): '{payload['prompt'][:30]}...'",
            success=False,
            duration=timeout,
            error=f"Generation timed out after {timeout}s - expected on {device_type}, consider using GPU"
        )
        test_suite.add_result(result)
        return [result]
    except Exception as e:
        print(f"❌ Generation error: {e}")
        result = TestResult(
            name=f"Generate ({service_name}): 'Test'",
            success=False,
            duration=0,
            error=f"Generation failed: {str(e)}"
        )
        test_suite.add_result(result)
        return [result]

# ============================================================================
# CONCURRENT TEST RUNNER - Run multiple tests simultaneously
# ============================================================================

async def run_concurrent_tests():
    """Run all tests concurrently for maximum speed."""
    print("🚀 Starting optimized API test suite...")
    print(f"📡 Testing API at: {config.base_url}")
    if config.test_gpu_service:
        print(f"📡 Also testing GPU API at: {config.gpu_base_url}")
    print(f"⚡ Running up to {config.concurrent_tests} tests concurrently")
    print("-" * 50)

    test_suite.start_time = time.time()

    # Define all test cases (fast tests)
    test_cases = [
        test_health_endpoint,
        test_root_endpoint,
        test_model_info_endpoint,
        test_invalid_requests,
    ]

    # Run fast tests with connection pooling
    async with get_client() as client:
        # Create semaphore to limit concurrent tests
        semaphore = asyncio.Semaphore(config.concurrent_tests)

        async def run_test_with_semaphore(test_func):
            async with semaphore:
                return await test_func(client)

        # Run all fast tests concurrently
        tasks = [run_test_with_semaphore(test_case) for test_case in test_cases]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        for result in results:
            if isinstance(result, Exception):
                test_suite.add_result(TestResult(
                    name="Unknown Test",
                    success=False,
                    duration=0,
                    error=f"Test failed with exception: {result}"
                ))
            else:
                test_suite.add_result(result)

    # Run text generation tests for CPU service
    await run_text_generation_tests(config.base_url, "CPU")

    # Run text generation tests for GPU service if enabled
    if config.test_gpu_service:
        await run_text_generation_tests(config.gpu_base_url, "GPU")

    # Show final summary
    test_suite.print_summary()

# ============================================================================
# PYTEST INTEGRATION - For running with pytest
# ============================================================================

@pytest.mark.asyncio
async def test_api_comprehensive():
    """Comprehensive test that runs all API tests."""
    await run_concurrent_tests()

    # Check if any tests failed
    failed_tests = [r for r in test_suite.results if not r.success]
    if failed_tests:
        pytest.fail(f"{len(failed_tests)} tests failed")

# Individual pytest tests for specific endpoints
@pytest.mark.asyncio
async def test_health():
    """Test health endpoint with pytest."""
    async with get_client() as client:
        result = await test_health_endpoint(client)
        assert result.success, f"Health check failed: {result.error}"

@pytest.mark.asyncio
async def test_generate():
    """Test text generation with pytest."""
    async with get_client() as client:
        result = await test_text_generation(client, "Test prompt", 30)
        assert result.success, f"Text generation failed: {result.error}"

# ============================================================================
# COMMAND LINE INTERFACE - Run tests directly
# ============================================================================

async def main():
    """Main function for running tests directly."""
    import sys

        # Check for command line arguments
    if "--skip-cpu-generation" in sys.argv:
        config.skip_generation_on_cpu = True
        print("⏭️  Skipping generation tests on CPU (--skip-cpu-generation flag)")

    if "--test-gpu" in sys.argv:
        config.test_gpu_service = True
        print("🚀 Enabling GPU service testing (--test-gpu flag)")

    if "--help" in sys.argv or "-h" in sys.argv:
        print("🚀 Optimized API Test Suite")
        print("Usage: python tests/test_api.py [options]")
        print("\nOptions:")
        print("  --skip-cpu-generation    Skip text generation tests when running on CPU")
        print("  --test-gpu              Also test GPU service on port 8001")
        print("  --help, -h              Show this help message")
        print("\nExamples:")
        print("  python tests/test_api.py                    # Run all tests")
        print("  python tests/test_api.py --skip-cpu-generation  # Skip generation on CPU")
        print("  python tests/test_api.py --test-gpu         # Test both CPU and GPU services")
        return

    try:
        await run_concurrent_tests()

        # Exit with appropriate code
        failed_count = len([r for r in test_suite.results if not r.success])
        exit(1 if failed_count > 0 else 0)

    except KeyboardInterrupt:
        print("\n⚠️  Tests interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        exit(1)

if __name__ == "__main__":
    """Run the test suite when executed directly."""
    asyncio.run(main())
