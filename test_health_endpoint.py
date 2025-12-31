#!/usr/bin/env python3
"""
Quick test script to verify your health endpoint configuration
Run this before setting up the full monitor
"""

import json
import sys
import requests
from datetime import datetime

def test_health_endpoint():
    """Test the health endpoint and display results"""
    
    print("=" * 80)
    print("Health Endpoint Configuration Test")
    print("=" * 80)
    
    # Load config
    try:
        with open('config/config.json', 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("❌ Error: config/config.json not found")
        print("   Please create it from config.json.template")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in config.json: {e}")
        return False
    
    # Get health endpoint
    health_endpoint = config.get('health_endpoint', {})
    url = health_endpoint.get('url')
    timeout = health_endpoint.get('timeout', 15)
    
    if not url:
        print("❌ Error: health_endpoint.url not configured")
        return False
    
    print(f"\n📍 Testing endpoint: {url}")
    print(f"⏱️  Timeout: {timeout} seconds")
    print(f"🔄 Retry attempts: {config.get('monitoring', {}).get('retry_attempts', 3)}")
    print("\n" + "-" * 80)
    
    # Test the endpoint
    try:
        print(f"\n⏳ Sending request...")
        start_time = datetime.now()
        response = requests.get(url, timeout=timeout)
        elapsed = (datetime.now() - start_time).total_seconds()
        
        print(f"✅ Response received in {elapsed:.2f} seconds")
        print(f"📊 HTTP Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"⚠️  Warning: Expected status 200, got {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
        
        # Parse JSON
        try:
            data = response.json()
            print("✅ Valid JSON response")
        except json.JSONDecodeError:
            print("❌ Error: Response is not valid JSON")
            print(f"Response: {response.text[:500]}")
            return False
        
        # Analyze response structure
        print("\n" + "=" * 80)
        print("Response Analysis")
        print("=" * 80)
        
        overall_status = data.get('status', 'UNKNOWN')
        print(f"\n📈 Overall Status: {overall_status}")
        
        # Check OCM services
        if 'ocm_services' in data:
            ocm = data['ocm_services']
            successful = ocm.get('successfullServices', [])
            failed = ocm.get('failedServices', [])
            
            print(f"\n🔧 OCM Services:")
            print(f"   ✅ Successful: {len(successful)}")
            print(f"   ❌ Failed: {len(failed)}")
            
            if successful:
                print(f"\n   Successful services:")
                for svc in successful[:5]:  # Show first 5
                    critical = "🔴 CRITICAL" if svc.get('isCritical') else "🟢 Normal"
                    print(f"      • {svc.get('microservice')}: {svc.get('status')} "
                          f"({svc.get('responseTime_ms')}ms) [{critical}]")
                if len(successful) > 5:
                    print(f"      ... and {len(successful) - 5} more")
            
            if failed:
                print(f"\n   ⚠️  Failed services:")
                for svc in failed:
                    critical = "🔴 CRITICAL" if svc.get('isCritical') else "🟢 Normal"
                    print(f"      • {svc.get('microservice')}: {svc.get('error', 'Unknown error')} [{critical}]")
        
        # Check functionalities
        functionalities = ['ingestion', 'ui', 'notification']
        print(f"\n🎯 Functionalities:")
        for func in functionalities:
            if func in data:
                func_data = data[func]
                func_status = func_data.get('status', 'UNKNOWN')
                failed = len(func_data.get('failedServices', []))
                successful = len(func_data.get('successfullServices', []))
                
                status_icon = "✅" if func_status == "OK" and failed == 0 else "❌"
                print(f"   {status_icon} {func.upper()}: {func_status} "
                      f"(✅ {successful} up, ❌ {failed} down)")
        
        # Summary
        print("\n" + "=" * 80)
        print("Test Summary")
        print("=" * 80)
        
        total_services = 0
        total_failed = 0
        critical_failed = 0
        
        if 'ocm_services' in data:
            ocm = data['ocm_services']
            successful = ocm.get('successfullServices', [])
            failed = ocm.get('failedServices', [])
            total_services += len(successful) + len(failed)
            total_failed += len(failed)
            critical_failed += len([s for s in failed if s.get('isCritical')])
        
        print(f"\n📊 Total Services: {total_services}")
        print(f"✅ Operational: {total_services - total_failed}")
        print(f"❌ Failed: {total_failed}")
        if critical_failed > 0:
            print(f"🔴 Critical Services Down: {critical_failed}")
        
        if total_failed == 0:
            print("\n✅ All systems operational!")
            print("   The monitor will NOT send alerts in this state.")
        else:
            print(f"\n⚠️  {total_failed} service(s) are down!")
            print("   The monitor WILL send email alerts for these failures.")
            if critical_failed > 0:
                print(f"   🚨 CRITICAL: {critical_failed} critical service(s) affected!")
        
        print("\n" + "=" * 80)
        print("✅ Health endpoint test completed successfully!")
        print("=" * 80)
        print("\nNext steps:")
        print("1. Review the configuration in config/config.json")
        print("2. Set up email alerts (SMTP settings)")
        print("3. Configure incident API endpoint")
        print("4. Run: python3 scripts/monitor.py")
        print("5. Set up cron job: bash setup_cron.sh")
        
        return True
        
    except requests.exceptions.Timeout:
        print(f"❌ Error: Request timed out after {timeout} seconds")
        print("   Suggestions:")
        print("   - Increase timeout in config.json")
        print("   - Check if server is responding slowly")
        print("   - Verify network connectivity")
        return False
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Error: Could not connect to {url}")
        print("   Suggestions:")
        print("   - Verify the URL is correct")
        print("   - Check if the server is running")
        print("   - Test with: curl " + url)
        print("   - Check firewall/network settings")
        return False
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print(f"   Exception type: {type(e).__name__}")
        return False

if __name__ == '__main__':
    success = test_health_endpoint()
    sys.exit(0 if success else 1)

# Made with Bob
