import type {
  ApiErrorEnvelope,
  CameraOut,
  LoginRequest,
  LoginResponse,
  ReviewRequest,
  StatisticsOverview,
  UserProfile,
  ViolationDetail,
  ViolationFilters,
  ViolationListResponse,
} from '../types';
import { buildViolationQueryParams } from '../utils/filters';

const TOKEN_STORAGE_KEY = 'aegis_jwt_token';

const RAW_API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim() || '/api/v1';
export const API_BASE_URL = RAW_API_BASE.replace(/\/+$/, '');

export class ApiClientError extends Error {
  readonly status: number;
  readonly errorCode: string;

  constructor(status: number, errorCode: string, message: string) {
    super(message);
    this.name = 'ApiClientError';
    this.status = status;
    this.errorCode = errorCode;
  }
}

let unauthorizedCallback: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  unauthorizedCallback = handler;
}

export function getStoredToken(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      window.localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage quota / restricted storage environments
  }
}

function resolveEndpointUrl(path: string): string {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  if (normalizedPath.startsWith('/api/v1')) {
    if (API_BASE_URL.startsWith('http://') || API_BASE_URL.startsWith('https://')) {
      const origin = new URL(API_BASE_URL).origin;
      return `${origin}${normalizedPath}`;
    }
    return normalizedPath;
  }
  return `${API_BASE_URL}${normalizedPath}`;
}

export function buildMediaUrl(path: string | null | undefined): string {
  if (!path) return '';
  const resolved = resolveEndpointUrl(path);
  const token = getStoredToken();
  if (!token) return resolved;
  const sep = resolved.includes('?') ? '&' : '?';
  return `${resolved}${sep}token=${encodeURIComponent(token)}`;
}

export function buildAlertsWsUrl(): string {
  const configured = (import.meta.env.VITE_WS_URL as string | undefined)?.trim();
  if (configured && (configured.startsWith('ws://') || configured.startsWith('wss://'))) {
    return configured;
  }
  if (API_BASE_URL.startsWith('http://') || API_BASE_URL.startsWith('https://')) {
    const parsed = new URL(API_BASE_URL);
    const proto = parsed.protocol === 'https:' ? 'wss:' : 'ws:';
    return `${proto}//${parsed.host}${configured || '/ws/alerts'}`;
  }
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${proto}//${window.location.host}${configured || '/ws/alerts'}`;
}

async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (!headers.has('Content-Type') && init.body) {
    headers.set('Content-Type', 'application/json');
  }
  const token = getStoredToken();
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const response = await fetch(resolveEndpointUrl(path), {
    ...init,
    headers,
  });

  if (!response.ok) {
    let errorCode = `HTTP_${response.status}`;
    let message = `Request failed with status ${response.status}`;
    try {
      const body = (await response.json()) as Partial<ApiErrorEnvelope>;
      if (body.error_code) errorCode = body.error_code;
      if (body.message) message = body.message;
    } catch {
      // Fall back to default message
    }
    if (response.status === 401 && path !== '/auth/login') {
      setStoredToken(null);
      unauthorizedCallback?.();
    }
    throw new ApiClientError(response.status, errorCode, message);
  }

  return (await response.json()) as T;
}

export const apiClient = {
  login(payload: LoginRequest): Promise<LoginResponse> {
    return apiRequest<LoginResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  getMe(): Promise<UserProfile> {
    return apiRequest<UserProfile>('/auth/me');
  },

  getStatisticsOverview(): Promise<StatisticsOverview> {
    return apiRequest<StatisticsOverview>('/statistics/overview');
  },

  listCameras(): Promise<CameraOut[]> {
    return apiRequest<CameraOut[]>('/cameras');
  },

  listViolations(filters: Partial<ViolationFilters> = {}): Promise<ViolationListResponse> {
    const qs = buildViolationQueryParams(filters).toString();
    return apiRequest<ViolationListResponse>(qs ? `/violations?${qs}` : '/violations');
  },

  getViolationDetail(violationId: string): Promise<ViolationDetail> {
    return apiRequest<ViolationDetail>(`/violations/${encodeURIComponent(violationId)}`);
  },

  reviewViolation(violationId: string, payload: ReviewRequest): Promise<ViolationDetail> {
    return apiRequest<ViolationDetail>(`/violations/${encodeURIComponent(violationId)}/review`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  },
};
