import requests
import time

def read_file(filepath):
    try:
        with open(filepath, 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        return None

# Read the input files
depth = read_file('/tmp/depth.in')
key = read_file('/tmp/key.in')
message = read_file('/tmp/message.in')

# Configure connection to the server
server_ip = read_file('/tmp/server_ip.in')
url = f'http://{server_ip}:8000/sign'

# Validate inputs
try:
    depth_int = int(depth) if depth is not None else 1
except ValueError:
    depth_int = 1

# Wait until the server is reachable
while True:
    try:
        response = requests.get(f'http://{server_ip}:8000/health')
        if response.status_code == 200:
            print("Server is reachable.")
            break
    except Exception:
        print("Waiting for server...")
    time.sleep(1)

# Check if timing is enabled
record_time = False
try:
    with open("/tmp/time_enable.in", "r") as f:
        if f.read().strip() == "1":
            record_time = True
except FileNotFoundError:
    pass

if record_time:
    # Record start time
    start_time = time.time()

# Let the server compute the HMAC recursively `depth` times
data = message
for _ in range(depth_int):
    payload = {
        "key": key,
        "data": data
    }
    try:
        # Contact the server
        response = requests.post(url, json=payload)
        data = response.text
        print(f"Server response: {data}")
    except Exception as e:
        print(f"Failed to contact server: {e}")
        break

if record_time:
    # Measure end time and compute duration
    end_time = time.time()
    computation_time = end_time - start_time

    # Write the computation time to a file
    try:
        with open("/tmp/time.out", "w") as f:
            f.write(f"{computation_time}\n")
    except Exception as e:
        print(f"Failed to write time output: {e}")

# Signal the server to stop
try:
    requests.post(f'http://{server_ip}:8000/stop')
except:
    # The server probably killed itself before getting the response
    pass

# Write the final output to a file
output_file = '/tmp/output.out'
try:
    with open(output_file, 'w') as f:
        f.write(data)
    print(f"Output written to {output_file}")
except Exception as e:
    print(f"Failed to write output: {e}")