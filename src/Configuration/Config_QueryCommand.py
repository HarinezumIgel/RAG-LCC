"""Configuration metadata used by the query command interface."""

from dataclasses import dataclass

from Chat.Query.QueryCommandMetadata import (FLOW_SWITCH_TO_SESSION_ATTR,
                                             FRIENDLY_TOKEN_MAP,
                                             SET_DIRECT_VALUE_TOKENS,
                                             SETTINGS_LAYOUT)


@dataclass(frozen=True)
class QueryCommandConfig:
    flow_switch_to_session_attr: dict[str, str]
    friendly_token_map: dict[str, str]
    set_direct_value_tokens: set[str]
    settings_layout: dict[str, dict[str, tuple[str, ...]]]


QUERY_COMMAND_CONFIG = QueryCommandConfig(
    flow_switch_to_session_attr=FLOW_SWITCH_TO_SESSION_ATTR,
    friendly_token_map=FRIENDLY_TOKEN_MAP,
    set_direct_value_tokens=SET_DIRECT_VALUE_TOKENS,
    settings_layout=SETTINGS_LAYOUT,
)
