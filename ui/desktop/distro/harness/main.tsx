/**
 * Renders the restyled primitives under the Void theme for screenshots and the
 * axe scan (distro/harness/check.mjs). Not part of the app build.
 */
import React from 'react';
import ReactDOM from 'react-dom/client';
import { IntlProvider } from 'react-intl';
import {
  ArrowUp,
  ChevronDown,
  ChevronRight,
  Copy,
  FolderOpen,
  MessageSquareText,
  Plus,
  Search,
  Send,
  Settings,
  Sparkles,
  Trash2,
  X,
} from 'lucide-react';
import { applyThemeTokens } from '../../src/theme/theme-tokens';
import { Button } from '../../src/components/ui/button';
import { Input } from '../../src/components/ui/input';
import { Switch } from '../../src/components/ui/switch';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '../../src/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../src/components/ui/tabs';
import ToolCallConfirmation from '../../src/components/ToolCallConfirmation';
import type { ActionRequired } from '../../src/types/message';
import LoadingGoose from '../../src/components/LoadingGoose';
import { ChatState } from '../../src/types/chatState';
import { ChatInputCard } from '../../src/components/ChatInputCard';
import { ToolIconWithStatus } from '../../src/components/ToolCallStatusIndicator';
import { Terminal } from '../../src/components/icons/toolcalls';
import Stop from '../../src/components/ui/Stop';

applyThemeTokens('void');

const variants = ['default', 'secondary', 'outline', 'ghost', 'destructive'] as const;

const approval = {
  type: 'actionRequired',
  data: {
    actionType: 'toolConfirmation',
    generation: 'g1',
    id: 'r1',
    toolName: 'developer__shell',
    arguments: { command: 'du -sh ~/build/* | sort -h' },
    reason: 'Check disk usage before cleanup',
  },
} as unknown as ActionRequired & { type: 'actionRequired' };

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="flex flex-col gap-4">
      <h2 className="text-xs uppercase tracking-widest text-text-tertiary font-mono">{title}</h2>
      {children}
    </section>
  );
}

function Harness() {
  const [on, setOn] = React.useState(true);
  return (
    <main className="flex flex-col gap-10 p-10 max-w-[1040px]">
      <h1 className="text-3xl font-light text-text-primary">Void</h1>

      <Section title="Buttons">
        {variants.map((variant) => (
          <div key={variant} className="flex items-center gap-5">
            <Button variant={variant}>Allow once</Button>
            <Button variant={variant} size="sm">
              <Plus /> New chat
            </Button>
            <Button variant={variant} size="lg">
              Large
            </Button>
            <Button variant={variant} shape="round" aria-label="Settings">
              <Settings />
            </Button>
            <Button variant={variant} disabled>
              Disabled
            </Button>
          </div>
        ))}
      </Section>

      <Section title="Inputs and switches">
        <div className="grid grid-cols-2 gap-5">
          <Input placeholder="Ask goose anything…" aria-label="Ask" />
          <Input defaultValue="Focused field" aria-label="Focused" data-testid="focus-me" />
          <Input defaultValue="Bad value" aria-invalid="true" aria-label="Invalid" />
          <Input placeholder="Disabled" disabled aria-label="Disabled" />
        </div>
        <div className="flex items-center gap-6 text-sm text-text-secondary">
          <label className="flex items-center gap-2">
            <Switch checked={on} onCheckedChange={setOn} /> Enabled
          </label>
          <label className="flex items-center gap-2">
            <Switch checked={false} /> Off
          </label>
          <label className="flex items-center gap-2">
            <Switch checked disabled /> Locked
          </label>
        </div>
      </Section>

      <Section title="Navigation">
        <div className="flex gap-10">
          <nav className="w-56 flex flex-col gap-0.5 bg-background-primary p-2 rounded-xl">
            {[
              ['Chat', MessageSquareText, true],
              ['Recipes', Sparkles, false],
              ['Projects', FolderOpen, false],
              ['Settings', Settings, false],
            ].map(([label, Icon, active]) => {
              const I = Icon as typeof X;
              return (
                <button
                  key={label as string}
                  aria-current={active ? 'page' : undefined}
                  data-slot="nav-row"
                  className={`flex items-center gap-3 px-3 py-2 text-sm rounded-full ${active ? 'bg-background-tertiary' : 'hover:bg-background-tertiary/60'}`}
                >
                  <I className="w-5 h-5 text-text-secondary" />
                  {label as string}
                </button>
              );
            })}
          </nav>
          <Tabs defaultValue="models">
            <TabsList>
              <TabsTrigger value="models">Models</TabsTrigger>
              <TabsTrigger value="chat">Chat</TabsTrigger>
              <TabsTrigger value="app">App</TabsTrigger>
            </TabsList>
            {['models', 'chat', 'app'].map((v) => (
              <TabsContent key={v} value={v} className="px-2 py-3 text-sm text-text-secondary">
                {v} settings
              </TabsContent>
            ))}
          </Tabs>
        </div>
      </Section>

      <Section title="Surfaces">
        <div className="grid grid-cols-2 gap-6 items-start">
          <Card className="rounded-lg">
            <CardHeader>
              <CardTitle>Extensions</CardTitle>
              <CardDescription>Tools goose can call while it works.</CardDescription>
            </CardHeader>
            <CardContent className="text-sm text-text-secondary">
              Secondary text on a raised card, with tertiary{' '}
              <span className="text-text-tertiary">metadata</span>.
            </CardContent>
          </Card>
          <ToolCallConfirmation sessionId="s1" isClicked={false} actionRequiredContent={approval} />
        </div>
        <div className="distro-facet distro-launcher w-[600px] flex flex-col bg-background-primary border border-border-primary overflow-hidden">
          <form className="shrink-0" style={{ height: 72 }}>
            <input
              className="w-full h-full bg-transparent text-text-primary text-xl px-6 outline-none placeholder:text-text-secondary"
              placeholder="Ask goose anything…"
              aria-label="Launcher"
            />
          </form>
        </div>
      </Section>

      <Section title="Chat">
        <div className="flex justify-end">
          <div className="user-message-bubble flex bg-text-primary text-background-primary rounded-xl py-2.5 px-4 text-sm">
            Why does the launcher flash white before it paints?
          </div>
        </div>
        <div className="goose-message-tool flex flex-col gap-2 w-[560px]">
          {(['loading', 'success', 'error', 'pending'] as const).map((status) => (
            <div
              key={status}
              className="w-full text-sm rounded-lg overflow-hidden border border-border-primary"
            >
              <Button
                variant="ghost"
                className="group w-full flex justify-between items-center pr-2 rounded-none"
              >
                <span className="flex items-center gap-2 text-sm">
                  <ToolIconWithStatus ToolIcon={Terminal} status={status} />
                  pnpm test ({status})
                </span>
                <ChevronRight className={status === 'success' ? 'rotate-90' : ''} />
              </Button>
            </div>
          ))}
        </div>
        <ChatInputCard className="w-[760px]">
          <div className="flex flex-col p-4 gap-2">
            <p className="px-3 pt-3 text-sm text-text-secondary">Ask goose anything…</p>
            <div className="flex justify-end gap-2">
              <Button
                size="sm"
                shape="round"
                variant="ghost"
                aria-label="Stop"
                className="bg-background-tertiary text-text-primary"
              >
                <Stop />
              </Button>
              <Button
                size="sm"
                shape="round"
                variant="ghost"
                aria-label="Send"
                className="bg-background-tertiary text-text-primary"
              >
                <ArrowUp className="w-4 h-4" strokeWidth={2.25} />
              </Button>
            </div>
          </div>
        </ChatInputCard>
      </Section>

      <Section title="Prose">
        <div className="prose prose-sm dark:prose-invert max-w-none">
          <p>
            Goose checked the build folder. Use <code>du -sh</code> to see sizes:
          </p>
          <ul>
            <li>
              Caches take most of the space
              <ul>
                <li>node_modules/.vite</li>
              </ul>
            </li>
            <li>Release artefacts are kept</li>
          </ul>
          <hr />
          <p>Nothing was deleted.</p>
        </div>
      </Section>

      <Section title="Presence">
        <div className="flex gap-8">
          <LoadingGoose chatState={ChatState.Thinking} />
          <LoadingGoose chatState={ChatState.Streaming} />
          <LoadingGoose chatState={ChatState.WaitingForUserInput} />
        </div>
      </Section>

      <Section title="Glyphs">
        <div className="flex gap-6 text-text-secondary">
          {[X, Plus, ChevronDown, Search, Send, Copy, Trash2, Settings].map((I, i) => (
            <I key={i} className="w-6 h-6" />
          ))}
        </div>
      </Section>
    </main>
  );
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <IntlProvider locale="en" defaultLocale="en" messages={{}} onError={() => {}}>
    <Harness />
  </IntlProvider>
);
