use crate::acp::tool_call_notifier::ToolCallNotifier;
use crate::agents::StateMachineServices;
use crate::conversation::message::{MessageContent, ToolChainSummary, ToolRequest};
use crate::session::SessionManager;
use crate::tool_call_labels::{generate_tool_chain_summary, generate_tool_title};
use agent_client_protocol::schema::v1::{
    Meta, SessionId, ToolCallId, ToolCallUpdate, ToolCallUpdateFields,
};
use rmcp::model::Role;
use serde_json::{json, Map, Value};
use std::sync::Arc;
use tokio::spawn;

use super::chain::ReadyToolChain;

const TOOL_CHAIN_SUMMARY_META_KEY: &str = "toolChainSummary";
const PERMISSION_REASON_META_KEY: &str = "permissionReason";

pub(crate) fn tool_chain_summary(chain_summary: &ToolChainSummary) -> (String, Value) {
    (
        TOOL_CHAIN_SUMMARY_META_KEY.to_string(),
        json!(chain_summary),
    )
}

fn build_chain_summary_update(
    tool_call_id: String,
    chain_summary: &ToolChainSummary,
) -> ToolCallUpdate {
    let goose_meta = Map::from_iter([tool_chain_summary(chain_summary)]);
    let mut meta = Meta::default();
    meta.insert("goose".to_string(), Value::Object(goose_meta));
    ToolCallUpdate::new(ToolCallId::new(tool_call_id), ToolCallUpdateFields::new()).meta(Some(meta))
}

pub(crate) fn spawn_tool_title_enrichment(
    services: &Arc<StateMachineServices>,
    tool_call_notifier: ToolCallNotifier,
    session_manager: &Arc<SessionManager>,
    session_id: &str,
    tool_request: &ToolRequest,
    intent: Option<String>,
) {
    let services = services.clone();
    let session_manager = session_manager.clone();
    let session_id = session_id.to_string();
    let tool_request = tool_request.clone();

    spawn(async move {
        if let Some(title) = generate_tool_title(
            services.as_ref(),
            session_manager.as_ref(),
            &session_id,
            &tool_request,
            intent.as_deref(),
        )
        .await
        {
            let _ = tool_call_notifier.send_update(ToolCallUpdate::new(
                ToolCallId::new(tool_request.id),
                ToolCallUpdateFields::new().title(title),
            ));
        }
    });
}

/// Generates a short reason (at most 40 characters) for a tool call that needs the
/// user's approval and sends it as `_meta.goose.permissionReason` on the tool call,
/// so approval prompts can say why the agent wants the permission.
pub(crate) fn spawn_permission_reason_enrichment(
    services: &Arc<StateMachineServices>,
    tool_call_notifier: ToolCallNotifier,
    session_manager: &Arc<SessionManager>,
    session_id: &str,
    tool_request: ToolRequest,
) {
    let services = services.clone();
    let session_manager = session_manager.clone();
    let session_id = session_id.to_string();

    spawn(async move {
        let intent =
            agent_intent_for_tool_request(&session_manager, &session_id, &tool_request.id).await;
        let Some(reason) = generate_tool_title(
            services.as_ref(),
            session_manager.as_ref(),
            &session_id,
            &tool_request,
            intent.as_deref(),
        )
        .await
        else {
            return;
        };

        let goose_meta = Map::from_iter([(
            PERMISSION_REASON_META_KEY.to_string(),
            Value::String(reason),
        )]);
        let mut meta = Meta::default();
        meta.insert("goose".to_string(), Value::Object(goose_meta));
        let _ = tool_call_notifier.send_update(
            ToolCallUpdate::new(
                ToolCallId::new(tool_request.id),
                ToolCallUpdateFields::new(),
            )
            .meta(Some(meta)),
        );
    });
}

/// The agent's own words before the tool call: the text of the assistant message
/// that holds the request, or of the closest assistant message before it in the turn.
async fn agent_intent_for_tool_request(
    session_manager: &SessionManager,
    session_id: &str,
    tool_request_id: &str,
) -> Option<String> {
    let session = session_manager.get_session(session_id, true).await.ok()?;
    let conversation = session.conversation?;
    let messages = conversation.messages();
    let request_index = messages.iter().rposition(|message| {
        message.content.iter().any(|content| {
            matches!(content, MessageContent::ToolRequest(request) if request.id == tool_request_id)
        })
    })?;
    messages[..=request_index]
        .iter()
        .rev()
        .take_while(|message| message.role == Role::Assistant)
        .map(|message| message.as_concat_text())
        .find(|text| !text.trim().is_empty())
}

pub(crate) fn spawn_chain_summary_enrichment(
    services: &Arc<StateMachineServices>,
    session_id: &SessionId,
    tool_call_notifier: ToolCallNotifier,
    session_manager: &Arc<SessionManager>,
    chain: ReadyToolChain,
) {
    let services = services.clone();
    let session_id = session_id.clone();
    let session_manager = session_manager.clone();

    spawn(async move {
        let ReadyToolChain { tool_requests } = chain;
        let first_tool_call_id = tool_requests[0].id.clone();

        let Some(summary) = generate_tool_chain_summary(
            services.as_ref(),
            session_manager.as_ref(),
            &session_id.0,
            &tool_requests,
        )
        .await
        else {
            return;
        };

        let update = build_chain_summary_update(first_tool_call_id, &summary);
        let _ = tool_call_notifier.send_update(update);
    });
}

#[cfg(test)]
mod tests {
    mod build_chain_summary_update {
        use super::super::build_chain_summary_update;
        use crate::conversation::message::ToolChainSummary;
        use serde_json::json;

        #[test]
        fn contains_only_the_chain_summary_delta() {
            let update = build_chain_summary_update(
                "req_1".to_string(),
                &ToolChainSummary {
                    summary: "applied dark mode".to_string(),
                    count: 4,
                },
            );

            assert_eq!(
                serde_json::to_value(update).expect("update should serialize"),
                json!({
                    "toolCallId": "req_1",
                    "_meta": {
                        "goose": {
                            "toolChainSummary": {
                                "summary": "applied dark mode",
                                "count": 4,
                            },
                        },
                    },
                }),
            );
        }
    }
}

#[cfg(test)]
mod permission_reason_tests {
    use super::*;
    use crate::config::GooseMode;
    use crate::conversation::message::Message;
    use crate::session::SessionType;
    use rmcp::model::{CallToolRequestParams, ErrorData};
    use std::path::PathBuf;
    use tempfile::TempDir;

    #[tokio::test]
    async fn agent_intent_is_the_closest_assistant_text_in_the_turn() {
        let temp_dir = TempDir::new().unwrap();
        let session_manager = SessionManager::new(temp_dir.path().join("sessions"));
        let session = session_manager
            .create_session(
                PathBuf::new(),
                "test".to_string(),
                SessionType::Hidden,
                GooseMode::Auto,
            )
            .await
            .unwrap();
        let call: Result<CallToolRequestParams, ErrorData> =
            Ok(CallToolRequestParams::new("developer__shell".to_string()));
        let messages = [
            Message::user()
                .with_id("m1")
                .with_text("an earlier question"),
            Message::assistant()
                .with_id("m2")
                .with_text("an earlier answer"),
            Message::user()
                .with_id("m3")
                .with_text("clean up the build"),
            Message::assistant()
                .with_id("m4")
                .with_text("I'll check disk usage first."),
            Message::assistant()
                .with_id("m5")
                .with_tool_request("request-1", call.clone()),
            Message::user().with_id("m6").with_text("now list files"),
            Message::assistant()
                .with_id("m7")
                .with_tool_request("request-2", call),
        ];
        for message in &messages {
            session_manager
                .add_message(&session.id, message)
                .await
                .unwrap();
        }

        let intent =
            |id: &'static str| agent_intent_for_tool_request(&session_manager, &session.id, id);
        assert_eq!(
            intent("request-1").await.as_deref(),
            Some("I'll check disk usage first.")
        );
        assert_eq!(intent("request-2").await, None);
        assert_eq!(intent("missing").await, None);
    }
}
