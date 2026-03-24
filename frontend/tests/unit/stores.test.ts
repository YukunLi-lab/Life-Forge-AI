/**
 * Unit tests for frontend stores
 */

import { useAppForgeStore, useGalleryStore, useUIStore } from '@/lib/stores';

describe('AppForgeStore', () => {
  beforeEach(() => {
    // Reset store before each test
    useAppForgeStore.setState({
      currentApp: null,
      forgeHistory: [],
      isForging: false,
      error: null,
    });
  });

  test('should set current app', () => {
    const mockApp = {
      id: '1',
      name: 'Test App',
      description: 'Test description',
      prompt: 'test prompt',
      code: 'test code',
      status: 'ready' as const,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      author: 'testuser',
    };

    useAppForgeStore.getState().setCurrentApp(mockApp);
    expect(useAppForgeStore.getState().currentApp).toEqual(mockApp);
  });

  test('should add app to history', () => {
    const mockApp = {
      id: '1',
      name: 'Test App',
      description: 'Test description',
      prompt: 'test prompt',
      code: 'test code',
      status: 'ready' as const,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      author: 'testuser',
    };

    useAppForgeStore.getState().addToHistory(mockApp);
    expect(useAppForgeStore.getState().forgeHistory).toHaveLength(1);
    expect(useAppForgeStore.getState().forgeHistory[0].name).toBe('Test App');
  });

  test('should limit history to 50 items', () => {
    // Add 60 apps
    for (let i = 0; i < 60; i++) {
      useAppForgeStore.getState().addToHistory({
        id: String(i),
        name: `App ${i}`,
        description: '',
        prompt: '',
        code: '',
        status: 'ready' as const,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        author: 'testuser',
      });
    }

    expect(useAppForgeStore.getState().forgeHistory).toHaveLength(50);
  });

  test('should update agent status', () => {
    const { updateAgent } = useAppForgeStore.getState();
    updateAgent('researcher', { status: 'working', progress: 50, message: 'Working...' });

    const researcher = useAppForgeStore.getState().agents.find((a) => a.name === 'researcher');
    expect(researcher?.status).toBe('working');
    expect(researcher?.progress).toBe(50);
  });

  test('should set forging state', () => {
    useAppForgeStore.getState().setForging(true);
    expect(useAppForgeStore.getState().isForging).toBe(true);
  });

  test('should set error state', () => {
    useAppForgeStore.getState().setError('Test error');
    expect(useAppForgeStore.getState().error).toBe('Test error');
  });

  test('should update app code', () => {
    const mockApp = {
      id: '1',
      name: 'Test App',
      description: '',
      prompt: '',
      code: 'original code',
      status: 'ready' as const,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      author: 'testuser',
    };

    useAppForgeStore.getState().setCurrentApp(mockApp);
    useAppForgeStore.getState().updateAppCode('new code');

    expect(useAppForgeStore.getState().currentApp?.code).toBe('new code');
  });
});

describe('GalleryStore', () => {
  beforeEach(() => {
    useGalleryStore.setState({
      apps: [],
      searchQuery: '',
      selectedCategory: 'all',
    });
  });

  test('should set apps', () => {
    const mockApps = [
      {
        id: '1',
        name: 'App 1',
        description: '',
        prompt: '',
        code: '',
        status: 'ready' as const,
        createdAt: '',
        updatedAt: '',
        author: 'user1',
      },
    ];

    useGalleryStore.getState().setApps(mockApps);
    expect(useGalleryStore.getState().apps).toHaveLength(1);
  });

  test('should set search query', () => {
    useGalleryStore.getState().setSearchQuery('budget');
    expect(useGalleryStore.getState().searchQuery).toBe('budget');
  });

  test('should set selected category', () => {
    useGalleryStore.getState().setSelectedCategory('finance');
    expect(useGalleryStore.getState().selectedCategory).toBe('finance');
  });

  test('should fork app', () => {
    const mockApps = [
      {
        id: '1',
        name: 'App 1',
        description: '',
        prompt: '',
        code: '',
        status: 'ready' as const,
        createdAt: '',
        updatedAt: '',
        author: 'user1',
        forks: 5,
      },
    ];

    useGalleryStore.setState({ apps: mockApps as any });
    useGalleryStore.getState().forkApp('1');

    expect(useGalleryStore.getState().apps[0].forks).toBe(6);
  });
});

describe('UIStore', () => {
  beforeEach(() => {
    useUIStore.setState({
      sidebarOpen: true,
      theme: 'system',
      editorPreviewSplit: 'horizontal',
    });
  });

  test('should toggle sidebar', () => {
    useUIStore.getState().setSidebarOpen(false);
    expect(useUIStore.getState().sidebarOpen).toBe(false);
  });

  test('should set theme', () => {
    useUIStore.getState().setTheme('dark');
    expect(useUIStore.getState().theme).toBe('dark');
  });

  test('should set editor preview split', () => {
    useUIStore.getState().setEditorPreviewSplit('vertical');
    expect(useUIStore.getState().editorPreviewSplit).toBe('vertical');
  });
});
