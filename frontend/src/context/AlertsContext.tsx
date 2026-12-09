import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from 'react';
import { apiClient, buildAlertsWsUrl } from '../api/client';
import type { ClipReadyData, ViolationSummary, WsAlertMessage } from '../types';
import { useAuth } from './AuthContext';

export type WsConnectionState = 'connecting' | 'connected' | 'reconnecting' | 'disconnected';

export interface AlertToast {
  id: string;
  title: string;
  violationId: string;
  cameraName: string;
  ruleType: string;
  severity: string;
  receivedAt: string;
}

interface AlertsContextValue {
  connectionState: WsConnectionState;
  liveFeed: ViolationSummary[];
  toasts: AlertToast[];
  clipReadyMap: Record<string, ClipReadyData>;
  alertVersion: number;
  dismissToast: (toastId: string) => void;
  refreshPendingFeed: () => Promise<void>;
}

const AlertsContext = createContext<AlertsContextValue | null>(null);

export function AlertsProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const [connectionState, setConnectionState] = useState<WsConnectionState>('disconnected');
  const [liveFeed, setLiveFeed] = useState<ViolationSummary[]>([]);
  const [toasts, setToasts] = useState<AlertToast[]>([]);
  const [clipReadyMap, setClipReadyMap] = useState<Record<string, ClipReadyData>>({});
  const [alertVersion, setAlertVersion] = useState<number>(0);

  const hasConnectedOnceRef = useRef<boolean>(false);
  const retryAttemptRef = useRef<number>(0);

  const dismissToast = useCallback((toastId: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== toastId));
  }, []);

  const refreshPendingFeed = useCallback(async () => {
    if (!user) return;
    try {
      const resp = await apiClient.listViolations({
        review_status: 'PENDING_REVIEW',
        page: 1,
        limit: 15,
      });
      setLiveFeed(resp.items);
      setAlertVersion((v) => v + 1);
    } catch {
      // Errors are surfaced cleanly by individual views
    }
  }, [user]);

  useEffect(() => {
    if (!user) {
      hasConnectedOnceRef.current = false;
      setConnectionState('disconnected');
      setLiveFeed([]);
      setToasts([]);
      setClipReadyMap({});
      return;
    }

    let disposed = false;
    let socket: WebSocket | null = null;
    let reconnectTimer: number | null = null;

    const connect = () => {
      if (disposed) return;
      setConnectionState(hasConnectedOnceRef.current ? 'reconnecting' : 'connecting');

      socket = new WebSocket(buildAlertsWsUrl());

      socket.onopen = () => {
        if (disposed) return;
        const isReconnect = hasConnectedOnceRef.current;
        hasConnectedOnceRef.current = true;
        retryAttemptRef.current = 0;
        setConnectionState('connected');
        // Always sync PENDING_REVIEW on reconnect (and initial mount)
        if (isReconnect) {
          void refreshPendingFeed();
        }
      };

      socket.onmessage = (event) => {
        if (disposed) return;
        try {
          const parsed = JSON.parse(String(event.data)) as WsAlertMessage;
          if (parsed.event_type === 'NEW_INCIDENT') {
            const d = parsed.data;
            const summary: ViolationSummary = {
              violation_id: d.violation_id,
              camera_id: d.camera_id,
              camera_name: d.camera_name,
              rule_type: d.rule_type,
              severity: d.severity,
              review_status: d.review_status,
              confidence_score: 0.0,
              trigger_timestamp: d.trigger_timestamp,
              keyframe_url: d.keyframe_url,
              clip_status: d.clip_status,
            };

            setLiveFeed((prev) => {
              const deduped = prev.filter((item) => item.violation_id !== summary.violation_id);
              return [summary, ...deduped].slice(0, 20);
            });
            setAlertVersion((v) => v + 1);

            const toastId = `${d.violation_id}-${Date.now()}`;
            setToasts((prev) =>
              [
                {
                  id: toastId,
                  title: 'Potential Violation Detected, Requires Review',
                  violationId: d.violation_id,
                  cameraName: d.camera_name,
                  ruleType: d.rule_type,
                  severity: d.severity,
                  receivedAt: parsed.timestamp,
                },
                ...prev,
              ].slice(0, 4),
            );
          } else if (parsed.event_type === 'CLIP_READY') {
            const d = parsed.data;
            setClipReadyMap((prev) => ({ ...prev, [d.violation_id]: d }));
            setLiveFeed((prev) =>
              prev.map((item) =>
                item.violation_id === d.violation_id
                  ? { ...item, clip_status: d.clip_status }
                  : item,
              ),
            );
          }
        } catch {
          // Ignore malformed WS payloads
        }
      };

      socket.onerror = () => {
        socket?.close();
      };

      socket.onclose = () => {
        if (disposed) return;
        setConnectionState('reconnecting');
        const delayMs = Math.min(10000, 1000 * 2 ** retryAttemptRef.current);
        retryAttemptRef.current += 1;
        reconnectTimer = window.setTimeout(connect, delayMs);
      };
    };

    void refreshPendingFeed();
    connect();

    return () => {
      disposed = true;
      if (reconnectTimer !== null) {
        window.clearTimeout(reconnectTimer);
      }
      if (socket && socket.readyState === WebSocket.OPEN) {
        socket.close();
      } else if (socket && socket.readyState === WebSocket.CONNECTING) {
        socket.close();
      }
    };
  }, [user, refreshPendingFeed]);

  return (
    <AlertsContext.Provider
      value={{
        connectionState,
        liveFeed,
        toasts,
        clipReadyMap,
        alertVersion,
        dismissToast,
        refreshPendingFeed,
      }}
    >
      {children}
    </AlertsContext.Provider>
  );
}

export function useAlerts(): AlertsContextValue {
  const ctx = useContext(AlertsContext);
  if (!ctx) {
    throw new Error('useAlerts must be used within an AlertsProvider');
  }
  return ctx;
}
