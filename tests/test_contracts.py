# Author: Tom Sapletta · https://tom.sapletta.com
# Part of the ifURI solution.
from __future__ import annotations

import pytest

pytest.importorskip("urirun_connectors_toolkit.contract_gate")
pytest.importorskip("urirun_contract.contract_lint")

import urirun_connector_email as mail  # noqa: E402
from urirun_connector_email import core  # noqa: E402
from urirun_connector_email.contracts import CONTRACTS  # noqa: E402
from urirun_connectors_toolkit.contract_gate import conform, envelope_violation  # noqa: E402
from urirun_contract.contract_lint import lint_handler_signatures  # noqa: E402


ROUTE_CLASSIFY = "email://host/message/query/classify"


def test_contracts_conform():
    conform(CONTRACTS)


def test_contracts_match_live_handler_signatures():
    problems = lint_handler_signatures(CONTRACTS, mail.urirun_bindings(), conn_uri=core.conn.uri)
    assert problems == []


def test_bindings_carry_contract_metadata():
    bindings = mail.urirun_bindings()["bindings"]
    assert set(CONTRACTS) == {uri.removeprefix("email://host/") for uri in bindings}
    contract = bindings[ROUTE_CLASSIFY]["meta"]["contract"]
    assert contract["effect"] == "query"
    assert contract["reversible"] is False
    assert contract["output"]["spam_count"] == "int"


def test_classify_output_satisfies_contract():
    env = core.message_query_classify([
        {"uid": "1", "subject": "Lottery winner", "from": "x@example.com"}
    ])
    bad = envelope_violation(CONTRACTS["message/query/classify"], env)
    assert bad is None, f"classify output violates contract: {bad}\nenvelope={env}"
