import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import LoadingGoose from '../components/LoadingGoose';
import { ChatState } from '../types/chatState';
import { IntlTestWrapper } from '../i18n/test-utils';

const presence = (chatState: ChatState) =>
  render(<LoadingGoose chatState={chatState} />, {
    wrapper: IntlTestWrapper,
  }).container.querySelector('.distro-presence');

describe('presence mark', () => {
  it.each([
    [ChatState.Thinking, 'thinking'],
    [ChatState.Streaming, 'streaming'],
    [ChatState.WaitingForUserInput, 'waiting'],
  ])('replaces the goose animation while %s', (state, variant) => {
    const mark = presence(state);
    expect(mark).not.toBeNull();
    expect(mark?.getAttribute('data-variant')).toBe(variant);
    expect(mark?.querySelectorAll('path')).toHaveLength(6);
  });
});
