import { useCallback, useEffect, useRef, useState } from 'react';
import { defineMessages, useIntl } from '../i18n';
import { getInitialWorkingDir } from '../utils/workingDir';
import { createSession } from '../sessions';
import { useChatSession } from '../hooks/useChatSession';
import { ChatState } from '../types/chatState';
import { errorMessage } from '../utils/conversionUtils';
import MessageList from './MessageList';

const messages = defineMessages({
  placeholder: {
    id: 'launcher.placeholder',
    defaultMessage: 'Ask goose anything...',
  },
  followUpPlaceholder: {
    id: 'launcher.followUpPlaceholder',
    defaultMessage: 'Ask a follow-up, or press Enter to close',
  },
  hints: {
    id: 'launcher.hints',
    defaultMessage: 'Esc to close · {modifier}+Enter to open in a chat window',
  },
  startFailed: {
    id: 'launcher.startFailed',
    defaultMessage: "Couldn't start a session: {error}",
  },
});

const LAUNCHER_INPUT_HEIGHT = 80;

const BUSY_STATES = new Set<ChatState>([
  ChatState.LoadingConversation,
  ChatState.Thinking,
  ChatState.Streaming,
  ChatState.Compacting,
  ChatState.WaitingForUserInput,
  ChatState.RestartingAgent,
]);

interface LauncherRun {
  sessionId: string;
  dir: string;
  prompt: string;
}

interface LauncherConversationProps {
  run: LauncherRun;
  onBusyChange: (busy: boolean) => void;
  registerSubmit: (submit: (text: string) => void) => void;
}

function LauncherConversation({ run, onBusyChange, registerSubmit }: LauncherConversationProps) {
  const noop = useCallback(() => {}, []);
  const { session, messages, chatState, handleSubmit, submitElicitationResponse } = useChatSession({
    sessionId: run.sessionId,
    onStreamFinish: noop,
  });
  const initialPromptSent = useRef(false);

  useEffect(() => {
    if (initialPromptSent.current || !session || chatState !== ChatState.Idle) {
      return;
    }
    initialPromptSent.current = true;
    void handleSubmit({ msg: run.prompt, images: [] });
  }, [chatState, handleSubmit, run.prompt, session]);

  const busy = !initialPromptSent.current || BUSY_STATES.has(chatState);
  useEffect(() => onBusyChange(busy), [busy, onBusyChange]);

  useEffect(() => {
    registerSubmit((text) => void handleSubmit({ msg: text, images: [] }));
  }, [handleSubmit, registerSubmit]);

  return (
    <MessageList
      messages={messages}
      sessionId={run.sessionId}
      isUserMessage={(message) => message.role === 'user'}
      isStreamingMessage={chatState === ChatState.Streaming}
      submitElicitationResponse={submitElicitationResponse}
    />
  );
}

export default function LauncherView() {
  const intl = useIntl();
  const [query, setQuery] = useState('');
  const [run, setRun] = useState<LauncherRun | null>(null);
  const [starting, setStarting] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);
  const submitFollowUp = useRef<(text: string) => void>(() => {});
  const pinned = starting || busy;

  const registerSubmit = useCallback((submit: (text: string) => void) => {
    submitFollowUp.current = submit;
  }, []);

  useEffect(() => {
    const content = contentRef.current;
    if (!content) {
      return;
    }
    const report = () =>
      window.electron.updateLauncher({
        height: LAUNCHER_INPUT_HEIGHT + (run || error ? content.offsetHeight : 0),
        pinned,
      });
    report();
    if (typeof ResizeObserver === 'undefined') {
      return;
    }
    const observer = new ResizeObserver(report);
    observer.observe(content);
    return () => observer.disconnect();
  }, [error, pinned, run]);

  const start = async (prompt: string) => {
    const dir = getInitialWorkingDir();
    setStarting(true);
    setError(null);
    try {
      const session = await createSession(dir);
      setRun({ sessionId: session.id, dir, prompt });
    } catch (startError) {
      setError(intl.formatMessage(messages.startFailed, { error: errorMessage(startError) }));
    } finally {
      setStarting(false);
    }
  };

  const openInChatWindow = () => {
    if (run) {
      window.electron.createChatWindow({ resumeSessionId: run.sessionId, dir: run.dir });
    } else if (query.trim()) {
      window.electron.createChatWindow({ query, dir: getInitialWorkingDir() });
    } else {
      return;
    }
    setTimeout(() => window.electron.closeWindow(), 200);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const text = query.trim();
    if (!text) {
      if (run && !pinned) {
        window.electron.closeWindow();
      }
      return;
    }
    if (pinned) {
      return;
    }
    setQuery('');
    if (run) {
      submitFollowUp.current(text);
    } else {
      void start(text);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      window.electron.closeWindow();
    } else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      openInChatWindow();
    }
  };

  const modifier = window.electron.platform === 'darwin' ? '⌘' : 'Ctrl';

  return (
    <div className="distro-facet distro-launcher h-screen w-screen flex flex-col bg-background-primary text-text-primary overflow-hidden border border-border-primary">
      <form onSubmit={handleSubmit} className="shrink-0" style={{ height: LAUNCHER_INPUT_HEIGHT }}>
        <input
          ref={inputRef}
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          className="w-full h-full bg-transparent text-text-primary text-xl px-6 outline-none placeholder:text-text-secondary"
          placeholder={intl.formatMessage(
            run ? messages.followUpPlaceholder : messages.placeholder
          )}
          aria-busy={pinned}
          autoFocus
        />
      </form>
      <div className="flex-1 min-h-0 overflow-y-auto border-t border-border-primary">
        <div ref={contentRef} className="px-6 py-4" data-testid="launcher-content">
          {error && <div className="text-sm text-text-danger">{error}</div>}
          {run && (
            <>
              <LauncherConversation
                run={run}
                onBusyChange={setBusy}
                registerSubmit={registerSubmit}
              />
              <div className="mt-3 text-xs text-text-secondary">
                {intl.formatMessage(messages.hints, { modifier })}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
