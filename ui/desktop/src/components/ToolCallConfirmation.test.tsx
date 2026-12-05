import { act, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { IntlTestWrapper } from '../i18n/test-utils';
import type { ActionRequired } from '../types/message';
import ToolCallConfirmation from './ToolCallConfirmation';

vi.mock('./ToolApprovalButtons', () => ({
  default: ({ data }: { data: { generation?: string } }) => (
    <div data-testid="approval-buttons" data-generation={data.generation} />
  ),
}));

const securityPrompt = 'This command sends a local file to a remote service.';

const actionRequiredContent = {
  type: 'actionRequired',
  data: {
    actionType: 'toolConfirmation',
    generation: 'permission-generation-1',
    id: 'request-1',
    toolName: 'developer__shell',
    arguments: {
      command: 'upload /home/alice/private.txt to files.example.test',
    },
    prompt: securityPrompt,
  },
} as ActionRequired & { type: 'actionRequired' };

describe('ToolCallConfirmation', () => {
  it('shows the concrete tool arguments before approval', () => {
    render(
      <ToolCallConfirmation
        sessionId="session-1"
        isClicked={false}
        actionRequiredContent={actionRequiredContent}
      />,
      { wrapper: IntlTestWrapper }
    );

    expect(screen.getByText('command')).toBeInTheDocument();
    expect(screen.getByText(/upload \/home\/alice\/private\.txt/)).toBeInTheDocument();
    expect(screen.getByTestId('approval-buttons')).toHaveAttribute(
      'data-generation',
      'permission-generation-1'
    );
  });

  it('shows the security prompt before approval', () => {
    render(
      <ToolCallConfirmation
        sessionId="session-1"
        isClicked={false}
        actionRequiredContent={actionRequiredContent}
      />,
      { wrapper: IntlTestWrapper }
    );

    expect(screen.getByText(securityPrompt)).toBeInTheDocument();
    expect(screen.getByTestId('approval-buttons')).toBeInTheDocument();
  });

  describe('permission reason', () => {
    const withReason = (reason?: string) =>
      ({
        ...actionRequiredContent,
        data: { ...actionRequiredContent.data, reason },
      }) as ActionRequired & { type: 'actionRequired' };

    it('leads with the generated reason', () => {
      render(
        <ToolCallConfirmation
          sessionId="session-1"
          isClicked={false}
          actionRequiredContent={withReason('upload notes for the shared review')}
        />,
        { wrapper: IntlTestWrapper }
      );

      expect(screen.getByTestId('permission-reason')).toHaveTextContent(
        'upload notes for the shared review'
      );
      expect(screen.getByText('Allow Shell?')).toBeInTheDocument();
    });

    it('never shows more than 40 characters', () => {
      render(
        <ToolCallConfirmation
          sessionId="session-1"
          isClicked={false}
          actionRequiredContent={withReason('x'.repeat(60))}
        />,
        { wrapper: IntlTestWrapper }
      );

      expect(screen.getByTestId('permission-reason').textContent).toHaveLength(40);
    });

    it('shows a placeholder while the reason is pending, then gives up', () => {
      vi.useFakeTimers();
      try {
        render(
          <ToolCallConfirmation
            sessionId="session-1"
            isClicked={false}
            actionRequiredContent={withReason(undefined)}
          />,
          { wrapper: IntlTestWrapper }
        );

        expect(screen.getByTestId('permission-reason-pending')).toBeInTheDocument();
        act(() => vi.advanceTimersByTime(5000));
        expect(screen.queryByTestId('permission-reason-pending')).not.toBeInTheDocument();
      } finally {
        vi.useRealTimers();
      }
    });

    it('shows no placeholder once the call was answered', () => {
      render(
        <ToolCallConfirmation
          sessionId="session-1"
          isClicked
          actionRequiredContent={withReason(undefined)}
        />,
        { wrapper: IntlTestWrapper }
      );

      expect(screen.queryByTestId('permission-reason-pending')).not.toBeInTheDocument();
    });
  });
});
