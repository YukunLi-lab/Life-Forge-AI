import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { devtools } from 'zustand/middleware';

// =============================================================================
// Types
// =============================================================================

export type AgentType = 'researcher' | 'coder' | 'tester' | 'deployer';
export type AppStatus = 'forging' | 'ready' | 'deploying' | 'deployed' | 'error';
export type AgentStatusType = 'idle' | 'working' | 'done' | 'error';

export interface ForgedApp {
  id: string;
  name: string;
  description: string;
  prompt: string;
  code: string;
  status: AppStatus;
  createdAt: string;
  updatedAt: string;
  forkedFrom?: string;
  author: string;
  authorAvatar?: string;
  forks?: number;
  likes?: number;
  category?: string;
  tags?: string[];
}

export interface AgentStatus {
  name: AgentType;
  status: AgentStatusType;
  progress: number;
  message: string;
}

// =============================================================================
// AppForgeStore - Manages app forging state
// =============================================================================

interface AppForgeState {
  // State (only persistable fields)
  currentApp: ForgedApp | null;
  forgeHistory: ForgedApp[];

  // Runtime state (NOT persisted)
  agents: AgentStatus[];
  isForging: boolean;
  error: string | null;

  // Actions
  setCurrentApp: (app: ForgedApp | null) => void;
  addToHistory: (app: ForgedApp) => void;
  updateAgent: (name: AgentType, update: Partial<AgentStatus>) => void;
  setForging: (isForging: boolean) => void;
  setError: (error: string | null) => void;
  updateAppCode: (code: string) => void;
  resetAgents: () => void;
}

const INITIAL_AGENTS: AgentStatus[] = [
  { name: 'researcher', status: 'idle', progress: 0, message: 'Ready to research' },
  { name: 'coder', status: 'idle', progress: 0, message: 'Ready to code' },
  { name: 'tester', status: 'idle', progress: 0, message: 'Ready to test' },
  { name: 'deployer', status: 'idle', progress: 0, message: 'Ready to deploy' },
];

export const useAppForgeStore = create<AppForgeState>()(
  devtools(
    persist(
      (set, get) => ({
        // Persisted state
        currentApp: null,
        forgeHistory: [],

        // Runtime state (initialized via get() to avoid stale closures)
        agents: INITIAL_AGENTS,
        isForging: false,
        error: null,

        // Actions
        setCurrentApp: (app) => set({ currentApp: app }),

        addToHistory: (app) =>
          set((state) => ({
            forgeHistory: [app, ...state.forgeHistory].slice(0, 50),
          })),

        updateAgent: (name, update) =>
          set((state) => ({
            agents: state.agents.map((a) =>
              a.name === name ? { ...a, ...update } : a
            ),
          })),

        setForging: (isForging) => set({ isForging }),

        setError: (error) => set({ error }),

        updateAppCode: (code) =>
          set((state) => ({
            currentApp: state.currentApp
              ? { ...state.currentApp, code, updatedAt: new Date().toISOString() }
              : null,
          })),

        resetAgents: () => set({ agents: INITIAL_AGENTS }),
      }),
      {
        name: 'life-forge-app-store',
        // Only persist persistent state, NOT runtime state
        partialize: (state) => ({
          currentApp: state.currentApp,
          forgeHistory: state.forgeHistory,
        }),
      }
    ),
    { name: 'AppForgeStore' }
  )
);

// =============================================================================
// GalleryStore - Manages gallery state
// =============================================================================

interface GalleryState {
  apps: ForgedApp[];
  searchQuery: string;
  selectedCategory: string;
  setApps: (apps: ForgedApp[]) => void;
  setSearchQuery: (query: string) => void;
  setSelectedCategory: (category: string) => void;
  forkApp: (appId: string) => void;
}

export const useGalleryStore = create<GalleryState>()(
  devtools(
    persist(
      (set) => ({
        apps: [],
        searchQuery: '',
        selectedCategory: 'all',
        setApps: (apps) => set({ apps }),
        setSearchQuery: (searchQuery) => set({ searchQuery }),
        setSelectedCategory: (selectedCategory) => set({ selectedCategory }),
        forkApp: (appId) =>
          set((state) => ({
            apps: state.apps.map((app) =>
              app.id === appId ? { ...app, forks: (app.forks ?? 0) + 1 } : app
            ),
          })),
      }),
      {
        name: 'life-forge-gallery-store',
        partialize: (state) => ({
          apps: state.apps,
          selectedCategory: state.selectedCategory,
        }),
      }
    ),
    { name: 'GalleryStore' }
  )
);

// =============================================================================
// UIStore - Manages UI preferences
// =============================================================================

type Theme = 'light' | 'dark' | 'system';
type EditorSplit = 'vertical' | 'horizontal';

interface UIState {
  sidebarOpen: boolean;
  theme: Theme;
  editorPreviewSplit: EditorSplit;
  setSidebarOpen: (open: boolean) => void;
  setTheme: (theme: Theme) => void;
  setEditorPreviewSplit: (split: EditorSplit) => void;
}

export const useUIStore = create<UIState>()(
  devtools(
    persist(
      (set) => ({
        sidebarOpen: true,
        theme: 'system' as Theme,
        editorPreviewSplit: 'horizontal' as EditorSplit,
        setSidebarOpen: (sidebarOpen) => set({ sidebarOpen }),
        setTheme: (theme) => set({ theme }),
        setEditorPreviewSplit: (editorPreviewSplit) => set({ editorPreviewSplit }),
      }),
      {
        name: 'life-forge-ui-store',
        partialize: (state) => ({
          theme: state.theme,
          sidebarOpen: state.sidebarOpen,
          editorPreviewSplit: state.editorPreviewSplit,
        }),
      }
    ),
    { name: 'UIStore' }
  )
);
