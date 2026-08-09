# KORRA AI Python SDK

Official Python SDK for the [KORRA AI Body Measurement API](https://korra.work).

## Installation

```bash
pip install aiscan-sdk
```

## Quick Start

```python
import aiscan

# Initialize client
client = aiscan.Client(api_key="korra_live_xxx")

# Extract measurements from photos
result = client.measurements.extract(
    front="front.jpg",
    side="side.jpg",
    height=175,
    gender="male",
    client_name="John Doe"
)

print(result)
# {'status': 'accepted', 'task_id': '...'}

# Check task status
status = client.measurements.status(result['task_id'])
print(status)
```

## Features

### Measurements

```python
# Extract from photos
result = client.measurements.extract(front, side, height)

# Estimate from height only
estimate = client.measurements.estimate(height=175, gender="male")

# List measurements
measurements = client.measurements.list(limit=20, offset=0)

# Get specific measurement
measurement = client.measurements.get("measurement-id")

# Get PDF report
pdf_bytes = client.measurements.pdf("measurement-id")

# Delete measurement
client.measurements.delete("measurement-id")
```

### Clients

```python
# List clients
clients = client.clients.list(search="John")

# Get client
client_data = client.clients.get("John Doe")

# Update client
client.clients.update("John Doe", email="john@example.com")

# Delete client
client.clients.delete("John Doe")

# Get client measurements
client_measurements = client.clients.measurements("John Doe")
```

### Subscriptions

```python
# Get subscription status
status = client.subscription.status()

# Get available plans
plans = client.subscription.plans()

# Upgrade plan
client.subscription.upgrade("pro")

# Downgrade plan
client.subscription.downgrade("basic")

# Cancel subscription
client.subscription.cancel()
```

### Profile

```python
# Get profile
profile = client.profile.get()

# Update profile
client.profile.update(
    company_name="My Tailor Shop",
    country_code="NG"
)
```

### Widget

```python
# Get widget config
config = client.widget.get_config()

# Update widget config
client.widget.update_config(
    primary_color="#FF0000",
    welcome_text="Get Measured!"
)

# Get public config
public_config = client.widget.get_public_config("merchant-id")
```

## Error Handling

```python
import aiscan

try:
    result = client.measurements.extract(front, side, height)
except aiscan.AuthenticationError:
    print("Invalid API key")
except aiscan.ValidationError as e:
    print(f"Validation error: {e}")
except aiscan.RateLimitError:
    print("Rate limit exceeded, please wait")
except aiscan.APIError as e:
    print(f"API error: {e}")
```

## Configuration

```python
client = aiscan.Client(
    api_key="korra_live_xxx",
    base_url="https://korra.work/api/v2",  # Default
    timeout=30,  # Default
    retries=3,  # Default
)
```

## License

MIT
