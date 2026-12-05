import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { IntlTestWrapper } from '../i18n/test-utils';
import { ChatState } from '../types/chatState';
import LauncherView from './LauncherView';

const createSession = vi.fn();
const handleSubmit = vi.fn();
let chatState = ChatState.Idle;

vi.mock('../sessions', () => ({
  createSession: (...args: unknown[]) => createSession(...args),
}));

vi.mock('../utils/workingDir', () => ({
  getInitialWorkingDir: () => '/work',
}));

vi.mock('../hooks/useChatSession', () => ({
  useChatSession: () => ({
    session: { id: 'session-1' },
    messages: [],
    chatState,
    handleSubmit,
    submitElicitationResponse: vi.fn(),
  }),
}));

vi.mock('./MessageList', () => ({
  default: () => <div data-testid="message-list" />,
}));

class ResizeObserverStub {
  observe() {}
  disconnect() {}
}

const electron = () => window.electron as unknown as Record<string, ReturnType<typeof vi.fn>>;

function renderLauncher() {
  render(<LauncherView />, { wrapper: IntlTestWrapper });
  return screen.getByRole('textbox');
}

async function submit(input: HTMLElement, text: string) {
  fireEvent.change(input, { target: { value: text } });
  await act(async () => {
    fireEvent.submit(input.closest('form')!);
  });
}

describe('LauncherView', () => {
  beforeEach(() => {
    vi.stubGlobal('ResizeObserver', ResizeObserverStub);
    chatState = ChatState.Idle;
    createSession.mockReset().mockResolvedValue({ id: 'session-1' });
    handleSubmit.mockReset().mockResolvedValue(undefined);
    Object.assign(window.electron, {
      updateLauncher: vi.fn(),
      closeWindow: vi.fn(),
      createChatWindow: vi.fn(),
    });
  });

  it('answers inline in a new session instead of opening a chat window', async () => {
    const input = renderLauncher();
    await submit(input, 'what time is it in Tokyo');

    expect(createSession).toHaveBeenCalledWith('/work');
    await waitFor(() =>
      expect(handleSubmit).toHaveBeenCalledWith({ msg: 'what time is it in Tokyo', images: [] })
    );
    expect(screen.getByTestId('message-list')).toBeInTheDocument();
    expect(electron().createChatWindow).not.toHaveBeenCalled();
  });

  it('stays open while the answer is in progress', async () => {
    chatState = ChatState.Streaming;
    const input = renderLauncher();
    await submit(input, 'summarise my notes');

    await waitFor(() =>
      expect(electron().updateLauncher).toHaveBeenLastCalledWith(
        expect.objectContaining({ pinned: true })
      )
    );
    await submit(input, '');
    expect(electron().closeWindow).not.toHaveBeenCalled();
  });

  it('closes on an empty Enter once the answer is done', async () => {
    const input = renderLauncher();
    await submit(input, 'hello');
    await waitFor(() => expect(handleSubmit).toHaveBeenCalled());

    await submit(input, '');
    expect(electron().closeWindow).toHaveBeenCalled();
  });

  it('opens the session in a chat window on Ctrl+Enter', async () => {
    const input = renderLauncher();
    await submit(input, 'hello');
    await waitFor(() => expect(handleSubmit).toHaveBeenCalled());

    fireEvent.keyDown(input, { key: 'Enter', ctrlKey: true });
    expect(electron().createChatWindow).toHaveBeenCalledWith({
      resumeSessionId: 'session-1',
      dir: '/work',
    });
  });

  it('shows an error when the session cannot start', async () => {
    createSession.mockRejectedValue(new Error('no provider configured'));
    const input = renderLauncher();
    await submit(input, 'hello');

    expect(await screen.findByText(/no provider configured/)).toBeInTheDocument();
  });
});
