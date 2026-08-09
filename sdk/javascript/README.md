# KORRA AI JavaScript SDK

Official JavaScript/TypeScript SDK for the [KORRA AI Body Measurement API](https://korra.work).

## Installation

```bash
npm install @aiscan/sdk
```

## Quick Start

```typescript
import { AIScan } from '@aiscan/sdk';

// Initialize client
const client = new AIScan({
  apiKey: 'korra_live_xxx'
});

// Extract measurements from photos
const result = await client.measurements.extract({
  front: frontFile,
  side: sideFile,
  height: 175,
  gender: 'male',
  clientName: 'John Doe'
});

console.log(result);
// { status: 'accepted', task_id: '...' }

// Check task status
const status = await client.measurements.status(result.task_id!);
console.log(status);
```

## Features

### Measurements

```typescript
// Extract from photos
const result = await client.measurements.extract({
  front: frontFile,
  side: sideFile,
  height: 175
});

// Estimate from height only
const estimate = await client.measurements.estimate({
  height: 175,
  gender: 'male'
});

// List measurements
const measurements = await client.measurements.list({
  limit: 20,
  offset: 0
});

// Get specific measurement
const measurement = await client.measurements.get('measurement-id');

// Get PDF report
const pdfBlob = await client.measurements.pdf('measurement-id');

// Delete measurement
await client.measurements.delete('measurement-id');
```

### Clients

```typescript
// List clients
const clients = await client.clients.list({
  search: 'John'
});

// Get client
const clientData = await client.clients.get('John Doe');

// Update client
await client.clients.update('John Doe', {
  email: 'john@example.com'
});

// Delete client
await client.clients.delete('John Doe');

// Get client measurements
const clientMeasurements = await client.clients.measurements('John Doe');
```

### Subscriptions

```typescript
// Get subscription status
const status = await client.subscription.status();

// Get available plans
const plans = await client.subscription.plans();

// Upgrade plan
await client.subscription.upgrade('pro');

// Downgrade plan
await client.subscription.downgrade('basic');

// Cancel subscription
await client.subscription.cancel();
```

### Profile

```typescript
// Get profile
const profile = await client.profile.get();

// Update profile
await client.profile.update({
  companyName: 'My Tailor Shop',
  countryCode: 'NG'
});
```

### Widget

```typescript
// Get widget config
const config = await client.widget.getConfig();

// Update widget config
await client.widget.updateConfig({
  primaryColor: '#FF0000',
  welcomeText: 'Get Measured!'
});

// Get public config
const publicConfig = await client.widget.getPublicConfig('merchant-id');
```

## Error Handling

```typescript
import { AIScan, AuthenticationError, ValidationError, RateLimitError, APIError } from '@aiscan/sdk';

try {
  const result = await client.measurements.extract({...});
} catch (error) {
  if (error instanceof AuthenticationError) {
    console.error('Invalid API key');
  } else if (error instanceof ValidationError) {
    console.error('Validation error:', error.message);
  } else if (error instanceof RateLimitError) {
    console.error('Rate limit exceeded');
  } else if (error instanceof APIError) {
    console.error('API error:', error.message);
  }
}
```

## Configuration

```typescript
const client = new AIScan({
  apiKey: 'korra_live_xxx',
  baseUrl: 'https://korra.work/api/v2', // Default
  timeout: 30000, // Default (ms)
  retries: 3 // Default
});
```

## TypeScript

This SDK is written in TypeScript and includes full type definitions. All methods and responses are fully typed.

## License

MIT
