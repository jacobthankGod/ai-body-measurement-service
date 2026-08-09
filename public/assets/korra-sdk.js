/**
 * KORRA Standalone SDK | V1.0.0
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

        // Sub-Modules
        this.measurements = new MeasurementModule(this);
        this.bodyModel = new BodyModelModule(this);
        this.consultation = new ConsultationModule(this);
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

        // 1. Prepare Multipart Data
        const fd = new FormData();
        fd.append('front', front);
        fd.append('side', side);
        fd.append('height', height);
        fd.append('gender', gender || 'male');
        fd.append('client_name', client_name || 'SDK Client');

        // 2. Submit Task
        const init = await this.sdk._request('/measurements/extract', {
            method: 'POST',
            body: fd
        });

        const taskId = init.task_id;
        if (!taskId) throw new Error("KORRA: Failed to initialize extraction task.");

        // 3. Automatic Polling Loop (The "Right Away" Promise)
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

            const interval = setInterval(poll, 2500); // Optimized polling interval
        });
    }

    async list(limit = 20) {
        // Future: Backend needs /measurements GET endpoint for SDK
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

// Export for various environments
if (typeof module !== 'undefined' && module.exports) {
    module.exports = KorraSDK;
} else {
    window.KorraSDK = KorraSDK;
}
