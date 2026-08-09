/**
 * KORRA Standalone SDK | V1.1.0
 * =============================
 * Industrial biometric AI infrastructure for any platform.
 * (c) 2026 KORRA AI
 */

class KorraSDK {
    constructor(config = {}) {
        if (!config.apiKey && !config.token) {
            console.error("❌ KORRA SDK: API Key or Auth Token required.");
        }
        this.apiKey = config.apiKey;
        this.token = config.token; // Optional: Supabase JWT
        this.host = config.host || 'https://korra.work';
        this.baseUrl = `${this.host}/api/v2`;

        // Core Modules
        this.measurements = new MeasurementModule(this);
        this.bodyModel = new BodyModelModule(this);
        this.consultation = new ConsultationModule(this);

        // Expanded Modules (V1.1.0)
        this.tryOn = new TryOnModule(this);
        this.invitations = new InvitationsModule(this);
        this.webhooks = new WebhooksModule(this);
        this.analytics = new AnalyticsModule(this);
        this.auth = new AuthModule(this);
    }

    async _request(path, options = {}) {
        const url = `${this.baseUrl}${path}`;
        const headers = { ...options.headers };

        if (this.apiKey) headers['X-API-Key'] = this.apiKey;
        if (this.token) headers['Authorization'] = `Bearer ${this.token}`;

        const response = await fetch(url, { ...options, headers });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(error.detail || `KORRA Error: ${response.status}`);
        }

        return response.json();
    }
}

class MeasurementModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    /**
     * Complete AI Extraction Flow
     * Abstracts: POST /extract -> Polling /status -> Resolve Result
     */
    async extract(params = {}) {
        const { front, side, height, gender, client_name, onProgress } = params;

        if (!front || !side || !height) {
            throw new Error("KORRA: Missing required parameters (front, side, height).");
        }

        const fd = new FormData();
        fd.append('front', front);
        fd.append('side', side);
        fd.append('height', height);
        fd.append('gender', gender || 'male');
        fd.append('client_name', client_name || 'SDK Client');

        const init = await this.sdk._request('/measurements/extract', {
            method: 'POST',
            body: fd
        });

        const taskId = init.task_id;
        if (!taskId) throw new Error("KORRA: Failed to initialize extraction task.");

        return new Promise((resolve, reject) => {
            const poll = async () => {
                try {
                    const status = await this.sdk._request(`/measurements/status/${taskId}`);
                    if (onProgress) onProgress(status);

                    if (status.status === 'completed') {
                        clearInterval(interval);
                        resolve(status);
                    } else if (status.status === 'failed') {
                        clearInterval(interval);
                        reject(new Error(status.error || "Extraction failed."));
                    }
                } catch (err) {
                    clearInterval(interval);
                    reject(err);
                }
            };
            const interval = setInterval(poll, 2500);
        });
    }

    async list(limit = 20) {
        return this.sdk._request(`/measurements?limit=${limit}`);
    }
}

class BodyModelModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    async compute(params = {}) {
        return this.sdk._request('/body-shape/compute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params)
        });
    }
}

class ConsultationModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    async ask(prompt, context = {}) {
        return this.sdk._request('/ai/assist', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, measurements: context })
        });
    }
}

class TryOnModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    /**
     * Virtual Try-On (OOTDiffusion)
     */
    async run(params = {}) {
        const { garment, person, scanId, attire } = params;
        const fd = new FormData();
        fd.append('garment_image', garment);
        if (person) fd.append('person_image', person);
        if (scanId) fd.append('scan_id', scanId);
        if (attire) fd.append('attire', attire);

        return this.sdk._request('/tryon', {
            method: 'POST',
            body: fd
        });
    }

    async listCaptures(userId) {
        return this.sdk._request(`/tryon/captures?user_id=${userId}`);
    }
}

class InvitationsModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    async send(email, name = null) {
        const fd = new FormData();
        fd.append('customer_email', email);
        if (name) fd.append('client_name', name);
        // Note: Backend requires merchant_id which is inferred from API Key usually,
        // but current route expects it as Form parameter.
        return this.sdk._request('/sharing/send-email', {
            method: 'POST',
            body: fd
        });
    }
}

class WebhooksModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    async list() {
        return this.sdk._request('/webhooks');
    }

    async register(url, events = ['scan_completed']) {
        return this.sdk._request('/webhooks/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ webhook_url: url, events })
        });
    }

    async delete(id) {
        return this.sdk._request(`/webhooks/${id}`, {
            method: 'DELETE'
        });
    }
}

class AnalyticsModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    async track(events = []) {
        return this.sdk._request('/analytics', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ events })
        });
    }
}

class AuthModule {
    constructor(sdk) {
        this.sdk = sdk;
    }

    async syncSnapchat(data = {}) {
        return this.sdk._request('/auth/snap-sync', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
    }
}

// Export for various environments
if (typeof module !== 'undefined' && module.exports) {
    module.exports = KorraSDK;
} else {
    window.KorraSDK = KorraSDK;
}
