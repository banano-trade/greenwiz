#!/usr/bin/env python3
"""
Debug script for Santa Banano distribution API
Run this to diagnose why Banano sending is broken
"""

import asyncio
import os
import sys
from typing import Any

import aiohttp

# Try to import settings
try:
    sys.path.insert(0, "/home/user/greenwiz/greenwiz")
    import utils.settings as settings

    auth_code = settings.BANANO_DISTRIBUTION_AUTH_CODE
    print(f"✓ Loaded BANANO_DISTRIBUTION_AUTH_CODE from settings")
    print(f"  Auth code exists: {bool(auth_code)}")
    print(f"  Auth code length: {len(auth_code) if auth_code else 0}")
except Exception as e:
    print(f"✗ Failed to load settings: {e}")
    auth_code = os.getenv("BANANO_DISTRIBUTION_AUTH_CODE")
    if auth_code:
        print(f"✓ Loaded BANANO_DISTRIBUTION_AUTH_CODE from environment")
    else:
        print(f"✗ No BANANO_DISTRIBUTION_AUTH_CODE found!")
        print("  Please set it as an environment variable or in settings_priv.py")
        sys.exit(1)

# API details
connect_url = "https://connect.cryptomonkeys.cc"
drop_banano_endpoint = "/accounts/api/v1/drop_ban_discord/"
test_user_id = 123456789  # Dummy test ID
test_amount = 0.01  # Very small amount for testing


async def test_api_endpoint():
    """Test the Banano distribution API"""

    print("\n" + "="*60)
    print("TESTING BANANO DISTRIBUTION API")
    print("="*60)

    full_url = f"{connect_url}{drop_banano_endpoint}"
    params = f"uid={test_user_id}&code={auth_code}&amount={test_amount}"
    final_url = f"{full_url}?{params}"

    print(f"\n1. Testing API endpoint:")
    print(f"   URL: {full_url}")
    print(f"   Test User ID: {test_user_id}")
    print(f"   Test Amount: {test_amount} BAN")

    async with aiohttp.ClientSession() as session:
        try:
            print(f"\n2. Making GET request...")
            response = await session.get(final_url)

            print(f"   ✓ Response status: {response.status}")
            print(f"   ✓ Response headers: {dict(response.headers)}")

            # Try to get JSON response
            try:
                json_resp: dict[str, Any] = await response.json()
                print(f"\n3. JSON Response:")
                print(f"   {json_resp}")

                # Analyze response
                print(f"\n4. Analysis:")
                if json_resp.get("success"):
                    print(f"   ✓ SUCCESS: API is working!")
                    print(f"   ✓ This means the API endpoint and auth are valid")
                    print(f"   ⚠ The issue might be that users aren't registered")
                else:
                    print(f"   ✗ FAILED: API returned success=False")

                    if not json_resp.get("wax"):
                        print(f"   → User not registered on monKeyconnect")
                        print(f"   → This is expected for test user ID")

                    if "error" in json_resp:
                        print(f"   → Error message: {json_resp['error']}")

                    if "message" in json_resp:
                        print(f"   → Message: {json_resp['message']}")

                    # Check for common issues
                    error_msg = str(json_resp).lower()
                    if "auth" in error_msg or "unauthorized" in error_msg:
                        print(f"\n   🔴 LIKELY ISSUE: Invalid or expired auth code")
                    elif "balance" in error_msg or "empty" in error_msg or "insufficient" in error_msg:
                        print(f"\n   🔴 LIKELY ISSUE: Distribution account is out of BAN")
                    elif "not found" in error_msg or "not registered" in error_msg:
                        print(f"\n   🟡 User not registered (expected for test)")

            except aiohttp.ContentTypeError as e:
                print(f"\n3. ✗ Response is not JSON")
                text = await response.text()
                print(f"   Raw response text:")
                print(f"   {text[:500]}")  # First 500 chars

                if response.status >= 400:
                    print(f"\n   🔴 LIKELY ISSUE: API endpoint error or changed")

        except aiohttp.ClientConnectorError as e:
            print(f"\n   ✗ CONNECTION FAILED: {e}")
            print(f"\n   🔴 LIKELY ISSUE: API server is down or unreachable")
            print(f"   → Check if https://connect.cryptomonkeys.cc is online")

        except Exception as e:
            print(f"\n   ✗ UNEXPECTED ERROR: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "="*60)
    print("SUMMARY:")
    print("="*60)
    print("If you see 'success: false' with 'wax: null', that's normal for test.")
    print("The key is whether the API responds at all.")
    print("\nPossible fixes:")
    print("1. If auth error → Update BANANO_DISTRIBUTION_AUTH_CODE")
    print("2. If balance/empty → Refill the distribution account")
    print("3. If connection error → Check if connect.cryptomonkeys.cc is up")
    print("4. If endpoint changed → Update the API endpoint URL")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(test_api_endpoint())
