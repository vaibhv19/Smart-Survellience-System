# Phase 01 — Frontend Setup and Reproducibility

**Document ID:** `M3-PHASE-01`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 1–3 (Stage 1 Master Timeline)  
**Deliverables:** Single-Page Application skeleton (Vite + React 18 + TypeScript), TailwindCSS styling system, React Router v6 structure, environment configuration, typed mock API service layer, and developer setup documentation.

---

## 1. Phase Objective
Establish a clean, reproducible, and performant frontend development environment for the educational surveillance web dashboard. The objective is to initialize a modern TypeScript React 18 single-page application using Vite, configure strict typing, establish an enterprise-grade directory structure, set up client-side routing, and configure a typed mock API service layer so that M3 development proceeds without blocking on backend availability.

---

## 2. Why This Phase Exists
Without a standardized frontend architecture, team members risk inconsistent code formatting, conflicting package managers, broken asset paths, and tight coupling between UI components and unstable backend endpoints. Phase 01 guarantees that:
- Any team member or academic evaluator can clone the repository, run `npm install`, execute `npm run dev`, and immediately launch a working development server.
- All API contracts are codified into TypeScript interfaces matching `BACKEND_API_SPEC.md` from day one.
- Mock fixtures allow full UI rendering and user-interaction testing during early development stages before M4 completes backend endpoints.

---

## 3. Prerequisites
- Node.js LTS (v18.18+ or v20.x) and `npm` (v9.x+) installed on the local system.
- Git repository cloned with access to project documentation:
  - [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md)
  - [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md)
  - [M3 — Frontend (`M3_FRONTEND.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M3_FRONTEND.md)

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly. M3 interacts exclusively with REST and WebSocket contracts.
- **M2 Dependency (Tracking & Rule Engine):** None directly. Tracking/rule events reach M3 via M4 API schemas.
- **M4 Dependency (Backend & Integration):** API contracts defined in `BACKEND_API_SPEC.md`. Physical M4 backend server is **NOT** required at this stage due to the mock service layer.

---

## 5. Inputs
- Project technical requirements from `FRONTEND_SPEC.md` specifying React 18, Vite, TailwindCSS, and Lucide React.
- REST API endpoint contracts and JSON schemas from `BACKEND_API_SPEC.md`.
- Milestone 1 UI targets from `00_MASTER_TIMELINE.md`.

---

## 6. Detailed Implementation Tasks

### 6.1 Project Initialization & Tooling Setup
- Initialize Vite project with React and TypeScript template in `src/frontend`:
  ```bash
  npm create vite@latest frontend -- --template react-ts
  cd frontend
  npm install
  ```
- Install core runtime dependencies:
  ```bash
  npm install react-router-dom axios lucide-react zustand clsx tailwind-merge
  ```
- Install development and testing dependencies:
  ```bash
  npm install -D tailwindcss postcss autoprefixer vitest @testing-library/react @testing-library/jest-dom jsdom @types/node
  npx tailwindcss init -p
  ```

### 6.2 Directory Architecture Configuration
Establish the standard modular project hierarchy under `frontend/src/`:
```
frontend/
├── public/
│   ├── favicon.ico
│   └── mock_evidence/
│       ├── keyframe_sample.jpg
│       └── clip_sample.mp4
├── src/
│   ├── assets/              # Static icons, institution logo, fallback images
│   ├── components/          # Reusable atomic & composite UI components
│   │   ├── common/          # Buttons, Badges, Modals, LoadingSkeletons
│   │   ├── layout/          # Navbar, Sidebar, PageContainer, Header
│   │   ├── live/            # CameraGrid, CameraCard, OverlayCanvas
│   │   ├── incidents/       # IncidentTable, FilterBar, TriageActionBar
│   │   └── evidence/        # KeyframeViewer, VideoPlayer, TelemetryPanel
│   ├── context/             # React contexts (AuthContext, AlertContext)
│   ├── hooks/               # Custom hooks (useAuth, useWebSocket, useIncidents)
│   ├── pages/               # Route-level page views (Dashboard, Incidents, etc.)
│   ├── services/            # API abstraction layer
│   │   ├── api.ts           # Axios instance with interceptors
│   │   ├── authService.ts   # Auth REST endpoints
│   │   ├── violationService.ts # Incident & Review endpoints
│   │   ├── cameraService.ts # Camera list & snapshot endpoints
│   │   └── mockApi.ts       # Typed in-memory mock implementation
│   ├── types/               # TypeScript interfaces matching backend contracts
│   │   ├── auth.ts
│   │   ├── camera.ts
│   │   ├── violation.ts
│   │   ├── rule.ts
│   │   └── analytics.ts
│   ├── utils/               # Formatting, coordinate conversion, date utilities
│   ├── App.tsx              # Application root with Route definitions
│   ├── main.tsx             # DOM entrypoint
│   └── index.css            # Tailwind directives and custom theme variables
├── .env.example             # Environment variable template
├── .env.local               # Local developer overrides (git-ignored)
├── tsconfig.json            # Strict TypeScript configuration with path aliases
├── vite.config.ts           # Vite build and dev server config
└── package.json
```

### 6.3 Environment Configuration
Create `.env.example` documenting all configuration parameters:
```env
# Frontend Environment Configuration
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/api/v1/ws/alerts
VITE_USE_MOCK_API=true
VITE_APP_TITLE="AI Surveillance Dashboard - Campus Safety"
VITE_TOKEN_STORAGE_KEY=surv_auth_token
```

### 6.4 TypeScript Contract Definitions
Define authoritative data structures in `src/types/violation.ts` adhering to `BACKEND_API_SPEC.md`:
```typescript
export type RuleType = 'RESTRICTED_AREA' | 'HELMET_VIOLATION' | 'PHONE_USAGE' | 'HIGH_SPEED_MOVEMENT';
export type SeverityLevel = 'LOW' | 'MEDIUM' | 'HIGH';
export type ReviewStatus = 'PENDING_REVIEW' | 'CONFIRMED' | 'DISMISSED' | 'UNDER_INVESTIGATION';
export type ClipStatus = 'PENDING' | 'READY' | 'FAILED';

export interface SpatialContext {
  zone_id: string;
  bounding_box: [number, number, number, number]; // [ymin, xmin, ymax, xmax] normalized
}

export interface BehaviorMetadata {
  dwell_time_seconds?: number;
  notes?: string;
  [key: string]: any;
}

export interface EvidenceInfo {
  evidence_id: string;
  keyframe_url: string;
  clip_url?: string;
  clip_status: ClipStatus;
  duration_seconds?: number;
}

export interface AuditLogEntry {
  timestamp: string;
  user_id: string;
  user_name: string;
  action: string;
  previous_status: ReviewStatus;
  new_status: ReviewStatus;
  notes: string;
}

export interface PotentialViolationItem {
  violation_id: string;
  camera_id: string;
  camera_name: string;
  rule_type: RuleType;
  severity: SeverityLevel;
  review_status: ReviewStatus;
  confidence_score: number;
  trigger_timestamp: string;
  keyframe_url: string;
  clip_status: ClipStatus;
}

export interface ViolationDetail extends PotentialViolationItem {
  rule_id: string;
  primary_track_id: number;
  trigger_pts_ms: number;
  spatial_context: SpatialContext;
  behavior_metadata: BehaviorMetadata;
  evidence: EvidenceInfo;
  audit_history: AuditLogEntry[];
}
```

### 6.5 Mock Service Layer Implementation
Create `src/services/mockApi.ts` offering simulated REST latency and realistic educational surveillance incident data (including Restricted-Area Entry, Helmet Violation, and Phone Usage incidents) to enable fully decoupled development.

---

## 7. Expected Technical Outputs
1. Initialized Vite + React + TypeScript workspace building with zero errors (`npm run build`).
2. Configured TailwindCSS design system with campus theme color palette in `tailwind.config.js`.
3. Working `App.tsx` routing shell using `react-router-dom` with placeholder routes for all 8 views.
4. Comprehensive `.env.example` file and `README.md` setup instructions.
5. In-memory typed mock service returning valid JSON fixtures when `VITE_USE_MOCK_API=true`.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/package.json`
- `frontend/vite.config.ts`
- `frontend/tsconfig.json`
- `frontend/tailwind.config.js`
- `frontend/src/index.css`
- `frontend/src/main.tsx`
- `frontend/src/App.tsx`
- `frontend/src/types/auth.ts`
- `frontend/src/types/camera.ts`
- `frontend/src/types/violation.ts`
- `frontend/src/types/rule.ts`
- `frontend/src/types/analytics.ts`
- `frontend/src/services/api.ts`
- `frontend/src/services/mockApi.ts`
- `frontend/README.md`

---

## 9. Data and API Requirements
- No active backend network connectivity required.
- The Axios client instance in `src/services/api.ts` switches between real REST calls and `mockApi.ts` based on `import.meta.env.VITE_USE_MOCK_API`.

---

## 10. UI States and Visual Feedback
- **Terminal Startup State:** Clean output from `npm run dev` showing local server running on `http://localhost:5173`.
- **Browser Initial Render:** Modern dark-slate dashboard container with header banner displaying project title and "Mock Mode Active" badge if mock switch is enabled.

---

## 11. Acceptance Criteria
- [ ] Running `npm install` installs all dependencies without peer-dependency errors or audit warnings.
- [ ] Running `npm run dev` boots the Vite development server in under 500ms on Windows/macOS/Linux.
- [ ] Running `npm run build` compiles TypeScript into static distribution bundle in `dist/` with zero type errors.
- [ ] Navigating to `http://localhost:5173` renders the route layout with functioning navigation links.
- [ ] Mock API successfully serves a list of 5 mock violations conforming to `BACKEND_API_SPEC.md`.

---

## 12. Tests and Verification
- **Unit Tests:** Execute `npm test` using Vitest to verify that TypeScript interfaces compile and mock service returns valid fixtures.
- **Type Checking:** Execute `npx tsc --noEmit` to verify 100% strict type compliance.
- **Reproducibility Verification:** Clone the repository into a fresh directory, run `npm install` and `npm run dev`, and confirm successful execution.

---

## 13. Integration Points
- Upstream: Consumes schema definitions from `BACKEND_API_SPEC.md`.
- Downstream: Unblocks Phase 02 (Design System) and Phase 03 (Authentication).

---

## 14. Parallel Work Possible with Other Members
- M1 can train YOLO detection models in parallel.
- M2 can construct ByteTrack and Zone rule evaluation logic in parallel.
- M4 can design database schemas and FastAPI routes in parallel.
- M3 is 100% self-sufficient using mock data fixtures.

---

## 15. What This Phase Unblocks
- Unblocks Phase 02 (Application Shell, Navigation, and Design System).
- Unblocks Phase 03 (Authentication and Role-Gated Layouts).

---

## 16. Potential Blockers and Failure Modes
- Node.js version incompatibility if a developer uses Node < 18 (Mitigation: Add `"engines": {"node": ">=18.0.0"}` in `package.json`).
- Path alias resolution failures between TypeScript and Vite (Mitigation: Configure `vite-tsconfig-paths` or explicit `resolve.alias` in `vite.config.ts`).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If npm registry is slow or offline, check in `package-lock.json` and utilize cached npm offline packages or a local mock server script.

---

## 18. Documentation and Update Requirements
- Write `frontend/README.md` detailing prerequisites, installation commands, mock mode usage, and environment variables.
- Keep `src/types/` synchronized whenever `BACKEND_API_SPEC.md` updates.
