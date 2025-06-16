# Fix for aiohttp ConnectionTimeoutError

## Problem
The error `AttributeError: module aiohttp has no attribute ConnectionTimeoutError` was occurring when starting the Master Architect Streamlit chat interface.

## Root Cause
The `litellm` package (version 1.72.6) was trying to use `aiohttp.ConnectionTimeoutError` and `aiohttp.SocketTimeoutError` which don't exist in aiohttp version 3.9.5.

## Solution Applied
Modified the file `/root/miniconda3/envs/py3.10/lib/python3.10/site-packages/litellm/llms/custom_httpx/aiohttp_transport.py` to comment out the non-existent exceptions:

```python
AIOHTTP_EXC_MAP: Dict = {
    # Order matters here, most specific exception first
    # Timeout related exceptions
    aiohttp.ServerTimeoutError: httpx.TimeoutException,
    # aiohttp.ConnectionTimeoutError: httpx.ConnectTimeout,  # Doesn't exist in aiohttp 3.9
    # aiohttp.SocketTimeoutError: httpx.ReadTimeout,  # Doesn't exist in aiohttp 3.9
    # ... rest of the exceptions
}
```

## Result
The Master Architect V2.0 Streamlit chat interface is now running successfully at http://localhost:8501

## Alternative Solutions
1. Downgrade aiohttp to an older version that has these exceptions
2. Upgrade litellm to a version that's compatible with aiohttp 3.9.5
3. Use a virtual environment with specific version requirements

## Note
This is a temporary fix. The proper solution would be to report this issue to the litellm maintainers or use compatible versions of the packages.