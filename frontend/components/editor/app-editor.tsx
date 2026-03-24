'use client';

import { useState, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import { useAppForgeStore, type ForgedApp } from '@/lib/stores';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import {
  Download,
  Save,
  Github,
  RefreshCw,
  PanelLeftClose,
  PanelRightClose,
  SplitSquareHorizontal,
  Maximize2,
  Play,
  Loader2,
  CheckCircle2,
  XCircle,
} from 'lucide-react';

interface AppEditorProps {
  app: ForgedApp;
}

export function AppEditor({ app }: AppEditorProps) {
  const { updateAppCode, currentApp, setCurrentApp } = useAppForgeStore();
  const [code, setCode] = useState(app.code);
  const [previewKey, setPreviewKey] = useState(0);
  const [isSaving, setIsSaving] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);
  const [splitMode, setSplitMode] = useState<'editor' | 'preview' | 'both'>('both');
  const [previewSrc, setPreviewSrc] = useState('');

  useEffect(() => {
    setCode(app.code);
  }, [app.id]);

  const handleCodeChange = (value: string | undefined) => {
    if (value !== undefined) {
      setCode(value);
      updateAppCode(value);
    }
  };

  const handleSave = async () => {
    setIsSaving(true);
    try {
      await fetch(`/api/apps/${app.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code }),
      });
    } catch (error) {
      console.error('Save error:', error);
    } finally {
      setIsSaving(false);
    }
  };

  const handleRefreshPreview = () => {
    setPreviewKey((k) => k + 1);
  };

  const generatePreviewSrc = () => {
    const htmlContent = `
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Preview</title>
  <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
  <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
  <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 16px; }
    * { box-sizing: border-box; }
  </style>
</head>
<body>
  <div id="root"></div>
  <script type="text/babel">
    ${code.replace(/export default/g, '').replace(/import .* from .*;?/g, '')}
  </script>
</body>
</html>`;
    return `data:text/html;base64,${btoa(unescape(encodeURIComponent(htmlContent)))}`;
  };

  return (
    <div className="flex flex-col h-[calc(100vh-12rem)] border rounded-lg overflow-hidden">
      {/* Toolbar */}
      <div className="flex items-center justify-between px-4 py-2 border-b bg-muted/50">
        <div className="flex items-center gap-2">
          <Badge variant="secondary">{app.name}</Badge>
          <span className="text-sm text-muted-foreground">
            {code.length.toLocaleString()} chars
          </span>
        </div>

        <div className="flex items-center gap-1">
          {/* Split mode toggle */}
          <div className="flex border rounded-md overflow-hidden mr-2">
            <Button
              variant={splitMode === 'both' ? 'secondary' : 'ghost'}
              size="sm"
              className="rounded-none h-8 px-2"
              onClick={() => setSplitMode('both')}
            >
              <SplitSquareHorizontal className="h-4 w-4" />
            </Button>
            <Button
              variant={splitMode === 'editor' ? 'secondary' : 'ghost'}
              size="sm"
              className="rounded-none h-8 px-2"
              onClick={() => setSplitMode('editor')}
            >
              <PanelLeftClose className="h-4 w-4" />
            </Button>
            <Button
              variant={splitMode === 'preview' ? 'secondary' : 'ghost'}
              size="sm"
              className="rounded-none h-8 px-2"
              onClick={() => setSplitMode('preview')}
            >
              <PanelRightClose className="h-4 w-4" />
            </Button>
          </div>

          <Button variant="outline" size="sm" className="gap-2" onClick={handleRefreshPreview}>
            <RefreshCw className="h-4 w-4" />
          </Button>
          <Button variant="outline" size="sm" className="gap-2" onClick={handleSave} disabled={isSaving}>
            {isSaving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
            Save
          </Button>
          <Button variant="outline" size="sm" className="gap-2">
            <Download className="h-4 w-4" />
          </Button>
          <Button variant="outline" size="sm" className="gap-2">
            <Github className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Editor + Preview */}
      <div className="flex-1 flex overflow-hidden">
        {/* Editor */}
        {splitMode !== 'preview' && (
          <div className={`${splitMode === 'both' ? 'w-1/2' : 'w-full'} border-r`}>
            <Editor
              height="100%"
              defaultLanguage="javascript"
              theme="vs-dark"
              value={code}
              onChange={handleCodeChange}
              options={{
                minimap: { enabled: false },
                fontSize: 14,
                lineNumbers: 'on',
                scrollBeyondLastLine: false,
                automaticLayout: true,
                tabSize: 2,
                wordWrap: 'on',
              }}
            />
          </div>
        )}

        {/* Preview */}
        {splitMode !== 'editor' && (
          <div className={`${splitMode === 'both' ? 'w-1/2' : 'w-full'} flex flex-col`}>
            <div className="flex items-center justify-between px-4 py-2 border-b bg-muted/30">
              <span className="text-sm font-medium">Preview</span>
              <Button variant="ghost" size="sm" className="gap-1 h-7">
                <Maximize2 className="h-3 w-3" />
                Fullscreen
              </Button>
            </div>
            <div className="flex-1 bg-white overflow-hidden">
              <iframe
                key={previewKey}
                src={generatePreviewSrc()}
                className="w-full h-full border-0"
                title="App Preview"
                sandbox="allow-scripts"
              />
            </div>
          </div>
        )}
      </div>

      {/* Status bar */}
      <div className="flex items-center justify-between px-4 py-1 border-t bg-muted/50 text-xs text-muted-foreground">
        <div className="flex items-center gap-4">
          <span>JavaScript</span>
          <span>UTF-8</span>
          <span>LF</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="flex items-center gap-1">
            <CheckCircle2 className="h-3 w-3 text-green-500" />
            Saved
          </span>
        </div>
      </div>
    </div>
  );
}
