"""Preflight tests never contact a cluster."""
import importlib.util
from pathlib import Path
import subprocess
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location("recipient_preflight", ROOT / "scripts/preflight.py")
preflight = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(preflight)
ARGS = ["--namespace", "recipient", "--model-secret", "model-key"]


def successful(command, **kwargs):
    output = "yes\n" if "can-i" in command else "resource/example\n"
    return subprocess.CompletedProcess(command, 0, output, "")


def test_success_and_read_only_commands(capsys):
    with patch.object(preflight.subprocess, "run", side_effect=successful) as run:
        assert preflight.main(ARGS + ["--pull-secret", "registry-key"]) == 0
    commands = [call.args[0] for call in run.call_args_list]
    for call in run.call_args_list:
        command = call.args[0]
        assert command[:2] == ["oc", "--request-timeout=10s"]
        assert command[2] == "get" or command[2:4] == ["auth", "can-i"]
        assert call.kwargs == dict(capture_output=True, text=True, timeout=15, check=False)
        if command[2] == "get":
            assert command[command.index("-o") + 1] == "name"
        if command[3] != "namespace":
            assert command[-2:] == ["--namespace", "recipient"]
    expected = {(verb, resource) for resource in (*preflight.CHART_RESOURCES, "routes.route.openshift.io")
                for verb in preflight.CHART_VERBS}
    expected |= {(verb, "secrets") for verb in preflight.HELM_SECRET_VERBS}
    expected |= set(preflight.WAIT_PERMISSIONS)
    assert {(c[4], c[5]) for c in commands if "can-i" in c} == expected
    assert any(c[2:5] == ["get", "secret", "registry-key"] for c in commands)
    output = capsys.readouterr().out
    assert "does not prove registry/model reachability" in output
    assert "independent successful installation" in output


@pytest.mark.parametrize("kind", ["denial", "absent_namespace", "absent_secret", "failure", "timeout", "missing_oc", "unexpected"])
def test_fail_closed_and_suppress_raw_output(kind, capsys):
    sensitive = "PRIVATE-CREDENTIAL-KUBECONFIG"

    def response(command, **kwargs):
        if kind == "timeout":
            raise subprocess.TimeoutExpired(command, 15, output=sensitive, stderr=sensitive)
        if kind == "missing_oc":
            raise FileNotFoundError(sensitive)
        if kind == "failure":
            return subprocess.CompletedProcess(command, 1, sensitive, sensitive)
        if kind == "unexpected" and "can-i" in command:
            return subprocess.CompletedProcess(command, 0, sensitive, sensitive)
        if kind == "denial" and "can-i" in command:
            return subprocess.CompletedProcess(command, 1, "no\n", sensitive)
        if ((kind == "absent_namespace" and command[2:4] == ["get", "namespace"])
                or (kind == "absent_secret" and command[2:4] == ["get", "secret"])):
            return subprocess.CompletedProcess(command, 0, "", "")
        return successful(command, **kwargs)

    with patch.object(preflight.subprocess, "run", side_effect=response):
        assert preflight.main(ARGS) == 1
    output = capsys.readouterr()
    assert sensitive not in output.out + output.err
    assert any(label in output.out for label in ("DENIED", "ABSENT", "ERROR"))


def test_no_route_and_duplicate_pull_secrets():
    with patch.object(preflight.subprocess, "run", side_effect=successful) as run:
        assert preflight.main(ARGS + ["--no-route", "--pull-secret", "pull", "--pull-secret", "pull"]) == 0
    commands = [call.args[0] for call in run.call_args_list]
    assert not any("routes.route.openshift.io" in c for c in commands)
    assert sum(c[2:5] == ["get", "secret", "pull"] for c in commands) == 1


@pytest.mark.parametrize("args", [[], ["--namespace", "--help"],
    ["--namespace", "bad.namespace", "--model-secret", "valid"],
    ["--namespace", "valid", "--model-secret", "bad\ncredential"],
    ARGS + ["--pull-secret", "--token=private"]])
def test_invalid_configuration_never_runs_oc(args):
    with patch.object(preflight.subprocess, "run") as run:
        with pytest.raises(SystemExit) as error:
            preflight.main(args)
        assert error.value.code == 2
        run.assert_not_called()
