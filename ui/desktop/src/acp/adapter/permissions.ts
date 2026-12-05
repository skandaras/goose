import type { RequestPermissionRequest } from '@agentclientprotocol/sdk/unstable';
import type { AcpPermissionRequest } from '../permissionRequestTypes';
import {
  type AcpChatStateChange,
  type AdapterState,
  DEFAULT_VISIBLE_MESSAGE_METADATA,
  isRecord,
  messagesChange,
  rawInputToArguments,
  toolIdentity,
} from './shared';

export function applyPermissionRequest(
  state: AdapterState,
  permissionRequest: AcpPermissionRequest
): AcpChatStateChange[] {
  const { generation, request } = permissionRequest;
  const toolCallId = request.toolCall.toolCallId;
  removePermissionRequestFromState(state, toolCallId);

  const identity = toolIdentity(request.toolCall);
  const prompt = permissionPrompt(request);

  state.messages.push({
    id: `acp_permission_${toolCallId}`,
    role: 'assistant',
    created: Math.floor(Date.now() / 1000),
    content: [
      {
        type: 'actionRequired',
        data: {
          actionType: 'toolConfirmation',
          generation,
          id: toolCallId,
          toolName: identity.toolName ?? request.toolCall.title ?? toolCallId,
          arguments: rawInputToArguments(request.toolCall.rawInput),
          ...(prompt ? { prompt } : {}),
        },
      },
    ],
    metadata: { ...DEFAULT_VISIBLE_MESSAGE_METADATA },
  });

  return messagesChange(state);
}

export const PERMISSION_REASON_MAX_CHARS = 40;

export function getPermissionReason(update: { _meta?: unknown }): string | undefined {
  if (!isRecord(update._meta) || !isRecord(update._meta.goose)) {
    return undefined;
  }
  const reason = update._meta.goose.permissionReason;
  if (typeof reason !== 'string' || !reason.trim()) {
    return undefined;
  }
  return reason.trim().slice(0, PERMISSION_REASON_MAX_CHARS);
}

/** Attaches a generated reason to the pending approval prompt for this tool call. */
export function applyPermissionReason(
  state: AdapterState,
  toolCallId: string,
  reason: string
): AcpChatStateChange[] {
  let changed = false;
  state.messages = state.messages.map((message) => {
    const index = message.content.findIndex(
      (content) =>
        content.type === 'actionRequired' &&
        content.data.actionType === 'toolConfirmation' &&
        content.data.id === toolCallId
    );
    const content = message.content[index];
    if (
      !content ||
      content.type !== 'actionRequired' ||
      content.data.actionType !== 'toolConfirmation'
    ) {
      return message;
    }
    changed = true;
    const nextContent = [...message.content];
    nextContent[index] = { ...content, data: { ...content.data, reason } };
    return { ...message, content: nextContent };
  });
  return changed ? messagesChange(state) : [];
}

export function cancelPermissionRequest(
  state: AdapterState,
  toolCallId: string,
  generation: string
): AcpChatStateChange[] {
  return removePermissionRequestFromState(state, toolCallId, generation)
    ? messagesChange(state)
    : [];
}

function removePermissionRequestFromState(
  state: AdapterState,
  toolCallId: string,
  generation?: string
): boolean {
  let changed = false;

  state.messages = state.messages.flatMap((message) => {
    const content = message.content.filter((content) => {
      const matches =
        content.type === 'actionRequired' &&
        content.data.actionType === 'toolConfirmation' &&
        content.data.id === toolCallId &&
        (generation === undefined || content.data.generation === generation);
      changed ||= matches;
      return !matches;
    });

    if (content.length === message.content.length) {
      return [message];
    }

    return content.length > 0 ? [{ ...message, content }] : [];
  });

  return changed;
}

function permissionPrompt(request: RequestPermissionRequest): string | undefined {
  for (const content of request.toolCall.content ?? []) {
    if (content.type === 'content' && content.content.type === 'text') {
      return content.content.text;
    }
  }

  return undefined;
}
