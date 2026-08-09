/**
 * KORRA AI Body Measurement SDK
 * Official JavaScript/TypeScript SDK for the KORRA AI API
 */

// Types
export interface AIScanConfig {
  apiKey: string;
  baseUrl?: string;
  timeout?: number;
  retries?: number;
}

export interface MeasurementResult {
  status: string;
  task_id?: string;
  measurements?: Record<string, number>;
  body_shape?: string;
  size_recommendation?: string;
  mesh_url?: string;
  landmarks?: Record<string, unknown>;
  error?: string;
}

export interface MeasurementEstimate {
  status: string;
  estimation_mode: string;
  measurements: Record<string, number>;
  body_shape: string;
  size_recommendation: string;
  confidence: string;
  note?: string;
}

export interface TaskStatus {
  status: string;
  created_at?: string;
  measurements?: Record<string, number>;
  body_shape?: string;
  size_recommendation?: string;
  mesh_url?: string;
  error?: string;
}

export interface SubscriptionStatus {
  status: boolean;
  data: {
    tier: string;
    quota: {
      limit: number;
      used: number;
      remaining: number;
    };
    reset_date: string;
  };
}

export interface HealthStatus {
  status: string;
  version: string;
  environment: string;
  timestamp: string;
}

export interface Measurement {
  id: string;
  client_name: string;
  height: number;
  gender: string;
  body_shape: string;
  size_recommendation: string;
  mesh_url: string;
  created_at: string;
}

export interface Client {
  name: string;
  gender: string;
  scan_count: number;
  first_scan: string;
  last_scan: string;
  measurement_ids: string[];
}

// Main SDK Class
export class AIScan {
  private config: Required<AIScanConfig>;

  constructor(config: AIScanConfig) {
    this.config = {
      apiKey: config.apiKey,
      baseUrl: config.baseUrl || 'https://korra.work/api/v2',
      timeout: config.timeout || 30000,
      retries: config.retries || 3,
    };
  }

  // Measurement methods
  measurements = {
    /**
     * Extract body measurements from photos
     */
    extract: async (params: {
      front: File | Buffer;
      side: File | Buffer;
      height: number;
      gender?: string;
      client_name?: string;
    }): Promise<MeasurementResult> => {
      const formData = new FormData();
      formData.append('front', params.front as Blob);
      formData.append('side', params.side as Blob);
      formData.append('height', params.height.toString());
      formData.append('gender', params.gender || 'male');
      formData.append('client_name', params.client_name || 'Unnamed Client');

      const response = await this.request('POST', '/measurements/extract', formData);
      return response.json();
    },

    /**
     * Estimate measurements from height only (no photos needed)
     */
    estimate: async (params: {
      height: number;
      gender?: string;
    }): Promise<MeasurementEstimate> => {
      const formData = new FormData();
      formData.append('height', params.height.toString());
      formData.append('gender', params.gender || 'male');

      const response = await this.request('POST', '/measurements/estimate', formData);
      return response.json();
    },

    /**
     * Get task status
     */
    status: async (taskId: string): Promise<TaskStatus> => {
      const response = await this.request('GET', `/measurements/status/${taskId}`);
      return response.json();
    },

    /**
     * List all measurements
     */
    list: async (params?: {
      limit?: number;
      offset?: number;
    }): Promise<{ status: boolean; data: { measurements: Measurement[]; total: number } }> => {
      const query = new URLSearchParams();
      if (params?.limit) query.append('limit', params.limit.toString());
      if (params?.offset) query.append('offset', params.offset.toString());

      const response = await this.request('GET', `/measurements?${query.toString()}`);
      return response.json();
    },

    /**
     * Get a specific measurement
     */
    get: async (measurementId: string): Promise<{ status: boolean; data: Measurement }> => {
      const response = await this.request('GET', `/measurements/${measurementId}`);
      return response.json();
    },

    /**
     * Delete a measurement
     */
    delete: async (measurementId: string): Promise<{ status: boolean; message: string }> => {
      const response = await this.request('DELETE', `/measurements/${measurementId}`);
      return response.json();
    },

    /**
     * Get measurement PDF
     */
    pdf: async (measurementId: string): Promise<Blob> => {
      const response = await this.request('GET', `/measurements/${measurementId}/pdf`);
      return response.blob();
    },

    /**
     * Back-calculate SMPL parameters from manual edits
     */
    backCalculate: async (
      measurementId: string,
      manualMeasurements: Record<string, number>
    ): Promise<{ status: string; new_betas: number[] }> => {
      const response = await this.request(
        'POST',
        `/measurements/${measurementId}/back-calculate`,
        manualMeasurements
      );
      return response.json();
    },
  };

  // Client methods
  clients = {
    /**
     * List all clients
     */
    list: async (params?: {
      limit?: number;
      offset?: number;
      search?: string;
      gender?: string;
    }): Promise<{ status: boolean; data: { clients: Client[]; total: number } }> => {
      const query = new URLSearchParams();
      if (params?.limit) query.append('limit', params.limit.toString());
      if (params?.offset) query.append('offset', params.offset.toString());
      if (params?.search) query.append('search', params.search);
      if (params?.gender) query.append('gender', params.gender);

      const response = await this.request('GET', `/clients?${query.toString()}`);
      return response.json();
    },

    /**
     * Get a specific client
     */
    get: async (clientName: string): Promise<{ status: boolean; data: Client }> => {
      const response = await this.request('GET', `/clients/${encodeURIComponent(clientName)}`);
      return response.json();
    },

    /**
     * Update client information
     */
    update: async (
      clientName: string,
      data: Partial<{
        full_name: string;
        email: string;
        phone: string;
        gender: string;
        notes: string;
        tags: string[];
        preferences: Record<string, unknown>;
      }>
    ): Promise<{ status: boolean; message: string }> => {
      const response = await this.request(
        'PUT',
        `/clients/${encodeURIComponent(clientName)}`,
        data
      );
      return response.json();
    },

    /**
     * Delete a client
     */
    delete: async (clientName: string): Promise<{ status: boolean; message: string }> => {
      const response = await this.request(
        'DELETE',
        `/clients/${encodeURIComponent(clientName)}`
      );
      return response.json();
    },

    /**
     * Get client measurements
     */
    measurements: async (
      clientName: string,
      params?: { limit?: number; offset?: number }
    ): Promise<{ status: boolean; data: { measurements: Measurement[]; total: number } }> => {
      const query = new URLSearchParams();
      if (params?.limit) query.append('limit', params.limit.toString());
      if (params?.offset) query.append('offset', params.offset.toString());

      const response = await this.request(
        'GET',
        `/clients/${encodeURIComponent(clientName)}/measurements?${query.toString()}`
      );
      return response.json();
    },
  };

  // Subscription methods
  subscription = {
    /**
     * Get subscription status
     */
    status: async (): Promise<SubscriptionStatus> => {
      const response = await this.request('GET', '/subscriptions/status');
      return response.json();
    },

    /**
     * Get available plans
     */
    plans: async (): Promise<{ status: boolean; data: { plans: unknown[] } }> => {
      const response = await this.request('GET', '/subscription-plans');
      return response.json();
    },

    /**
     * Upgrade subscription
     */
    upgrade: async (
      planId: string
    ): Promise<{ status: boolean; message: string; data: { previous_plan: string; new_plan: string } }> => {
      const response = await this.request('POST', `/subscriptions/upgrade?new_plan_id=${planId}`);
      return response.json();
    },

    /**
     * Downgrade subscription
     */
    downgrade: async (
      planId: string
    ): Promise<{ status: boolean; message: string; data: { current_plan: string; new_plan: string } }> => {
      const response = await this.request('POST', `/subscriptions/downgrade?new_plan_id=${planId}`);
      return response.json();
    },

    /**
     * Cancel subscription
     */
    cancel: async (): Promise<{ status: boolean; message: string }> => {
      const response = await this.request('POST', '/subscriptions/cancel');
      return response.json();
    },
  };

  // Profile methods
  profile = {
    /**
     * Get current user profile
     */
    get: async (): Promise<{ status: boolean; data: Record<string, unknown> }> => {
      const response = await this.request('GET', '/profile');
      return response.json();
    },

    /**
     * Update profile
     */
    update: async (
      data: Partial<{
        company_name: string;
        full_name: string;
        country_code: string;
        phone: string;
        website: string;
        bio: string;
        logo_url: string;
        brand_color: string;
        selected_plan: string;
        settings: Record<string, unknown>;
      }>
    ): Promise<{ status: boolean; message: string; data: Record<string, unknown> }> => {
      const response = await this.request('PUT', '/profile', data);
      return response.json();
    },
  };

  // Widget methods
  widget = {
    /**
     * Get widget configuration
     */
    getConfig: async (): Promise<{ status: boolean; data: Record<string, unknown> }> => {
      const response = await this.request('GET', '/widget/config');
      return response.json();
    },

    /**
     * Update widget configuration
     */
    updateConfig: async (
      data: Partial<{
        primary_color: string;
        secondary_color: string;
        background_color: string;
        text_color: string;
        border_radius: number;
        welcome_text: string;
        button_text: string;
        subtext: string;
        footer_text: string;
        logo_url: string;
        favicon_url: string;
        require_payment: boolean;
        require_height: boolean;
        require_name: boolean;
        require_email: boolean;
        require_phone: boolean;
        show_3d_preview: boolean;
        show_size_recommendation: boolean;
        show_measurement_chart: boolean;
        show_pdf_download: boolean;
        custom_css: string;
        custom_js: string;
        redirect_url: string;
        webhook_url: string;
      }>
    ): Promise<{ status: boolean; message: string; data: Record<string, unknown> }> => {
      const response = await this.request('PUT', '/widget/config', data);
      return response.json();
    },

    /**
     * Get public widget configuration
     */
    getPublicConfig: async (
      merchantId: string
    ): Promise<{ status: boolean; data: Record<string, unknown> }> => {
      const response = await this.request('GET', `/widget/config/${merchantId}`);
      return response.json();
    },
  };

  // Health check
  health = {
    /**
     * Check API health
     */
    check: async (): Promise<HealthStatus> => {
      const response = await this.request('GET', '/health');
      return response.json();
    },
  };

  // Private helper methods
  private async request(
    method: string,
    path: string,
    body?: unknown
  ): Promise<Response> {
    const url = `${this.config.baseUrl}${path}`;
    const headers: Record<string, string> = {
      'X-API-Key': this.config.apiKey,
    };

    if (body && !(body instanceof FormData)) {
      headers['Content-Type'] = 'application/json';
    }

    const options: RequestInit = {
      method,
      headers,
      body: body instanceof FormData ? body : body ? JSON.stringify(body) : undefined,
    };

    let lastError: Error | null = null;
    for (let attempt = 0; attempt <= this.config.retries; attempt++) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), this.config.timeout);

        const response = await fetch(url, {
          ...options,
          signal: controller.signal,
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
          const error = await response.json().catch(() => ({ detail: 'Request failed' }));
          throw new Error(error.detail || `HTTP ${response.status}`);
        }

        return response;
      } catch (error) {
        lastError = error as Error;
        if (attempt < this.config.retries) {
          await new Promise((resolve) => setTimeout(resolve, Math.pow(2, attempt) * 1000));
        }
      }
    }

    throw lastError;
  }
}

// Export default instance creator
export default AIScan;
