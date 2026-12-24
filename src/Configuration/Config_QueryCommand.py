"""Configuration metadata used by the query command interface."""

from dataclasses import dataclass

from Chat.Query.QueryCommandMetadata import (ASK_DIRECT_VALUE_TOKENS,
                                             FLOW_SWITCH_TO_SESSION_ATTR,
                                             FRIENDLY_TOKEN_MAP,
                                             PARSER_ONLY_TOKENS,
                                             SET_DIRECT_VALUE_TOKENS,
                                             SETTINGS_LAYOUT)


@dataclass(frozen=True)
class QueryCommandConfig:
    flow_switch_to_session_attr: dict[str, str]
    friendly_token_map: dict[str, str]
    parser_only_tokens: list[str]
    ask_direct_value_tokens: set[str]
    set_direct_value_tokens: set[str]
    settings_layout: dict[str, dict[str, tuple[str, ...]]]


QUERY_COMMAND_CONFIG = QueryCommandConfig(
    flow_switch_to_session_attr=FLOW_SWITCH_TO_SESSION_ATTR,
    friendly_token_map=FRIENDLY_TOKEN_MAP,
    parser_only_tokens=PARSER_ONLY_TOKENS,
    ask_direct_value_tokens=ASK_DIRECT_VALUE_TOKENS,
    set_direct_value_tokens=SET_DIRECT_VALUE_TOKENS,
    settings_layout=SETTINGS_LAYOUT,
)
