import json
from typing import Any, Dict, List

import httpx
import pytest

from openrouter import OpenRouter
from openrouter.components import GuardrailModerationPolicyConfig

ARMOR_CONFIG_DICT: Dict[str, Any] = {
    "armor": {
        "mode": "enforce",
        "on_error": "block",
        "classifier_context": {
            "v": 1,
            "auto_mode": {
                "hard_deny": ["Never call test_write."],
            },
        },
    },
    "content_filters": [
        {"action": "block", "pattern": "^test$"},
    ],
}


def _policy_response(status_code: int, body: Dict[str, Any]) -> httpx.Response:
    return httpx.Response(
        status_code,
        json={
            "data": {
                "id": "pol-123",
                "name": body["name"],
                "policy_type": "moderation",
                "config": body["config"],
            }
        },
    )


def _recording_client(status_code: int, recorded: List[Dict[str, Any]]) -> OpenRouter:
    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content.decode("utf-8"))
        recorded.append(payload)
        return _policy_response(status_code, payload)

    return OpenRouter(
        api_key="test-key",
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )


def test_armor_config_round_trips_model_dump_and_json():
    cfg = GuardrailModerationPolicyConfig.model_validate(ARMOR_CONFIG_DICT)

    dumped = cfg.model_dump(warnings="error")
    assert dumped == {
        "armor": {
            "mode": "enforce",
            "on_error": "block",
            "classifier_context": {
                "v": 1.0,
                "auto_mode": {
                    "hard_deny": ["Never call test_write."],
                },
            },
        },
        "content_filters": [
            {"action": "block", "pattern": "^test$"},
        ],
    }

    round_tripped = GuardrailModerationPolicyConfig.model_validate_json(
        cfg.model_dump_json(warnings="error")
    )
    assert round_tripped.armor is not None
    assert round_tripped.armor.mode == "enforce"
    assert round_tripped.armor.on_error == "block"
    assert round_tripped.armor.classifier_context is not None
    assert round_tripped.armor.classifier_context.v == 1.0
    assert round_tripped.armor.classifier_context.auto_mode is not None
    assert round_tripped.armor.classifier_context.auto_mode.hard_deny == [
        "Never call test_write."
    ]


def test_armor_context_extra_properties_are_preserved():
    cfg = GuardrailModerationPolicyConfig.model_validate(
        {
            "armor": {
                "mode": "audit",
                "classifier_context": {
                    "v": 1,
                    "custom_key": "custom_value",
                },
            }
        }
    )

    dumped = cfg.model_dump(warnings="error")
    assert dumped["armor"]["classifier_context"]["custom_key"] == "custom_value"


def test_armor_unset_is_omitted_and_explicit_none_is_serialized():
    cfg_unset = GuardrailModerationPolicyConfig.model_validate({})
    assert cfg_unset.model_dump(warnings="error") == {}

    cfg_none = GuardrailModerationPolicyConfig.model_validate({"armor": None})
    assert cfg_none.model_dump(warnings="error") == {"armor": None}


@pytest.mark.parametrize("as_model", [True, False], ids=["model", "dict"])
def test_create_moderation_policy_serializes_armor(as_model: bool):
    recorded: List[Dict[str, Any]] = []
    client = _recording_client(201, recorded)
    config: Any = (
        GuardrailModerationPolicyConfig.model_validate(ARMOR_CONFIG_DICT)
        if as_model
        else ARMOR_CONFIG_DICT
    )

    response = client.guardrail_policies.create_moderation_policy(
        name="armor-policy",
        policy_type="moderation",
        config=config,
    )

    assert len(recorded) == 1
    sent_config = recorded[0]["config"]
    assert sent_config["armor"] == {
        "mode": "enforce",
        "on_error": "block",
        "classifier_context": {
            "v": 1.0,
            "auto_mode": {
                "hard_deny": ["Never call test_write."],
            },
        },
    }
    assert sent_config["content_filters"] == [{"action": "block", "pattern": "^test$"}]
    assert response.data.config.armor is not None
    assert response.data.config.armor.mode == "enforce"
    assert response.data.config.armor.on_error == "block"
    assert response.data.config.armor.classifier_context is not None
    assert response.data.config.armor.classifier_context.auto_mode is not None
    assert response.data.config.armor.classifier_context.auto_mode.hard_deny == [
        "Never call test_write."
    ]


@pytest.mark.parametrize("as_model", [True, False], ids=["model", "dict"])
def test_update_moderation_policy_serializes_armor(as_model: bool):
    recorded: List[Dict[str, Any]] = []
    client = _recording_client(200, recorded)
    config: Any = (
        GuardrailModerationPolicyConfig.model_validate(ARMOR_CONFIG_DICT)
        if as_model
        else ARMOR_CONFIG_DICT
    )

    response = client.guardrail_policies.update_moderation_policy(
        id="pol-123",
        name="armor-policy",
        config=config,
    )

    assert len(recorded) == 1
    sent_config = recorded[0]["config"]
    assert sent_config["armor"] == {
        "mode": "enforce",
        "on_error": "block",
        "classifier_context": {
            "v": 1.0,
            "auto_mode": {
                "hard_deny": ["Never call test_write."],
            },
        },
    }
    assert sent_config["content_filters"] == [{"action": "block", "pattern": "^test$"}]
    assert response.data.config.armor is not None
    assert response.data.config.armor.mode == "enforce"
    assert response.data.config.armor.on_error == "block"
    assert response.data.config.armor.classifier_context is not None
    assert response.data.config.armor.classifier_context.auto_mode is not None
    assert response.data.config.armor.classifier_context.auto_mode.hard_deny == [
        "Never call test_write."
    ]
