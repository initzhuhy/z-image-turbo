#!/usr/bin/env python3
"""
Z-Image-Turbo API 测试客户端
用于验证 API Key 和接口是否正常工作
"""

import requests
import cloudscraper
import base64
from datetime import datetime

# API 配置
API_BASE_URL = "https://z-api.aioec.tech"
API_KEY = "sk-jjj"

def test_with_requests():
    """使用 requests 测试"""
    print("=" * 50)
    print("测试方式 1: 使用 requests")
    print("=" * 50)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "prompt": "A cute cat",
        "seed": 42
    }

    print(f"API URL: {API_BASE_URL}/proxy/generate")
    print(f"Headers: {headers}")
    print(f"Payload: {payload}")
    print()

    try:
        response = requests.post(
            f"{API_BASE_URL}/proxy/generate",
            headers=headers,
            json=payload,
            timeout=60
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Text: {response.text[:500] if len(response.text) > 500 else response.text}")

        if response.status_code == 200:
            result = response.json()
            if 'base64' in result:
                print("✅ 成功获取图片!")
                # 保存图片
                img_data = base64.b64decode(result['base64'])
                filename = f"test_requests_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                with open(filename, 'wb') as f:
                    f.write(img_data)
                print(f"图片已保存: {filename}")
        else:
            print(f"❌ 请求失败: {response.status_code}")

    except Exception as e:
        print(f"❌ 异常: {e}")


def test_with_cloudscraper():
    """使用 cloudscraper 测试"""
    print()
    print("=" * 50)
    print("测试方式 2: 使用 cloudscraper")
    print("=" * 50)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "prompt": "A cute cat",
        "seed": 42
    }

    print(f"API URL: {API_BASE_URL}/proxy/generate")
    print(f"Headers: {headers}")
    print(f"Payload: {payload}")
    print()

    try:
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'desktop': True
            }
        )

        response = scraper.post(
            f"{API_BASE_URL}/proxy/generate",
            headers=headers,
            json=payload,
            timeout=60
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response Text: {response.text[:500] if len(response.text) > 500 else response.text}")

        if response.status_code == 200:
            result = response.json()
            if 'base64' in result:
                print("✅ 成功获取图片!")
                # 保存图片
                img_data = base64.b64decode(result['base64'])
                filename = f"test_cloudscraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                with open(filename, 'wb') as f:
                    f.write(img_data)
                print(f"图片已保存: {filename}")
        else:
            print(f"❌ 请求失败: {response.status_code}")

    except Exception as e:
        print(f"❌ 异常: {e}")


def test_models_endpoint():
    """测试 models 接口"""
    print()
    print("=" * 50)
    print("测试方式 3: 测试 /proxy/v1/models 接口")
    print("=" * 50)

    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    try:
        response = requests.get(
            f"{API_BASE_URL}/proxy/v1/models",
            headers=headers,
            timeout=10
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")

    except Exception as e:
        print(f"❌ 异常: {e}")


def test_without_bearer():
    """测试不带 Bearer 前缀"""
    print()
    print("=" * 50)
    print("测试方式 4: Authorization 不带 Bearer 前缀")
    print("=" * 50)

    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "prompt": "A cute cat",
        "seed": 42
    }

    try:
        scraper = cloudscraper.create_scraper()
        response = scraper.post(
            f"{API_BASE_URL}/proxy/generate",
            headers=headers,
            json=payload,
            timeout=60
        )

        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500] if len(response.text) > 500 else response.text}")

    except Exception as e:
        print(f"❌ 异常: {e}")


if __name__ == "__main__":
    print("Z-Image-Turbo API 测试")
    print(f"API Key: {API_KEY[:10]}...{API_KEY[-4:]}")
    print()

    test_models_endpoint()
    test_with_requests()
    test_with_cloudscraper()
    test_without_bearer()
