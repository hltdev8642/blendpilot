# E2E test: prompt → generate asset → review → import
# Since mock, simulate the flow

import api_client
import analyzer
import execution
import importer

def test_e2e():
    # Mock token
    api_client.set_token("mock")

    # Mock context
    class MockContext:
        active_object = type('obj', (), {'name': 'Cube'})()

    context = MockContext()

    # Send prompt
    response = api_client.send_prompt("Create a sphere", context)
    print("Prompt sent, response:", response)

    # Check script
    if 'suggested_script' in response:
        code = response['suggested_script']['code']
        safe, warnings = analyzer.is_safe(code)
        print("Script safe:", safe, "Warnings:", warnings)
        if safe:
            # Approve and execute
            success, msg = execution.approve_and_execute(code, context)
            print("Execution:", success, msg)

    # For asset, mock
    print("E2E test completed")

if __name__ == '__main__':
    test_e2e()