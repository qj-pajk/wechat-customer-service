# -*- coding: utf-8 -*-
"""
WeChat API Test Script
Testing WeChat customer service system
"""

import requests
import time
from datetime import datetime
import hashlib

# Server address
BASE_URL = "http://localhost:5000"

def test_health():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("[TEST 1] Health Check")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        assert response.status_code == 200
        print("[PASS] Health check passed")
        return True
    except Exception as e:
        print(f"[FAIL] Health check failed: {e}")
        return False

def test_home():
    """Test home page"""
    print("\n" + "="*60)
    print("[TEST 2] Home Page")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {data}")
        assert response.status_code == 200
        print("[PASS] Home page test passed")
        return True
    except Exception as e:
        print(f"[FAIL] Home page test failed: {e}")
        return False

def test_wechat_validation():
    """Test WeChat server validation"""
    print("\n" + "="*60)
    print("[TEST 3] WeChat Server Validation")
    print("="*60)
    
    try:
        # Sample parameters sent during WeChat validation
        timestamp = str(int(time.time()))
        nonce = "123456"
        
        # Generate signature
        token = "test-token-12345"  # Must match WECHAT_TOKEN in .env
        data = sorted([token, timestamp, nonce])
        signature = hashlib.sha1(''.join(data).encode('utf-8')).hexdigest()
        echostr = "test-echo-string"
        
        params = {
            'signature': signature,
            'timestamp': timestamp,
            'nonce': nonce,
            'echostr': echostr
        }
        
        print(f"Parameters: signature={signature}, timestamp={timestamp}, nonce={nonce}")
        response = requests.get(f"{BASE_URL}/wechat", params=params, timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.text == echostr:
            print("[PASS] WeChat validation passed")
            return True
        else:
            print(f"[FAIL] WeChat validation failed (expected {echostr}, got {response.text})")
            return False
    
    except Exception as e:
        print(f"[FAIL] WeChat validation test error: {e}")
        return False

def test_wechat_message():
    """Test WeChat message processing"""
    print("\n" + "="*60)
    print("[TEST 4] WeChat Message Processing (Real AI Reply)")
    print("="*60)
    
    try:
        # WeChat message in XML format
        msg_xml = """<xml>
<ToUserName><![CDATA[gh_test_public_account]]></ToUserName>
<FromUserName><![CDATA[test_openid_12345]]></FromUserName>
<CreateTime>1348831860</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[Hello, can you help me?]]></Content>
<MsgId>1234567890123456</MsgId>
</xml>"""
        
        print("Sending message:")
        print(msg_xml)
        print("\n[WAIT] Waiting for AI reply (calling DeepSeek API)...")
        
        response = requests.post(
            f"{BASE_URL}/wechat",
            data=msg_xml,
            headers={'Content-Type': 'application/xml'},
            timeout=10  # Give AI enough time
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response (first 800 chars):")
        print(response.text[:800])
        
        # Check if valid XML response
        if '<xml>' in response.text and '<Content>' in response.text:
            print("\n[PASS] Message processing successful")
            print("       Returned valid XML reply message")
            
            # Try to extract reply content
            import xml.etree.ElementTree as ET
            try:
                root = ET.fromstring(response.text)
                content = root.find('Content')
                if content is not None:
                    reply_text = content.text
                    print(f"\n[AI REPLY]:")
                    print(f"   {reply_text}")
            except:
                pass
            
            return True
        else:
            print("\n[FAIL] Message processing may have issues (response is not valid XML)")
            return False
    
    except requests.exceptions.Timeout:
        print(f"[FAIL] Request timeout (AI API may be slow)")
        return False
    except Exception as e:
        print(f"[FAIL] Message processing test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("[START] Testing WeChat Customer Service System")
    print("="*60)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Server Address: {BASE_URL}")
    
    results = []
    
    try:
        # Wait for server to start
        print("\n[WAIT] Checking server connection...")
        for i in range(5):
            try:
                requests.get(f"{BASE_URL}/health", timeout=1)
                print("[OK] Server connected")
                break
            except:
                print(f"   Attempt {i+1}/5...")
                time.sleep(1)
        
        # Run tests
        results.append(("Health Check", test_health()))
        results.append(("Home Page", test_home()))
        results.append(("WeChat Validation", test_wechat_validation()))
        results.append(("Message Processing", test_wechat_message()))
        
        # Summary
        print("\n" + "="*60)
        print("[SUMMARY] Test Results")
        print("="*60)
        
        for test_name, result in results:
            status = "[PASS]" if result else "[FAIL]"
            print(f"{status} - {test_name}")
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        print(f"\nTotal: {passed}/{total} passed")
        
        if passed == total:
            print("\n[SUCCESS] All tests passed! System is working normally!")
        else:
            print(f"\n[WARNING] {total - passed} test(s) failed, please check logs")
    
    except Exception as e:
        print(f"\n[ERROR] Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Test interrupted by user")
    except Exception as e:
        print(f"\n\n[ERROR] Test exception: {e}")
        import traceback
        traceback.print_exc()
