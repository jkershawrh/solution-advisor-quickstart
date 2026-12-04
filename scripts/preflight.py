#!/usr/bin/env python3
"""Read-only namespace checks; never print raw oc output or read Secret data."""
import argparse
import re
import subprocess


# application.yaml resources: install, upgrade, rollback/uninstall, and --wait.
CHART_RESOURCES = ("deployments.apps", "services", "configmaps")
CHART_VERBS = ("get", "create", "patch", "delete")
# Helm's default Secret release-storage driver (not model/pull Secret creation).
HELM_SECRET_VERBS = ("get", "list", "create", "update", "delete")
WAIT_PERMISSIONS = (("list", "pods"), ("get", "pods"),
                    ("get", "replicasets.apps"), ("list", "replicasets.apps"))


def resource_name(value):
    if (len(value) > 253 or any(len(part) > 63 for part in value.split("."))
            or not re.fullmatch(r"[a-z0-9](?:[-a-z0-9]*[a-z0-9])?(?:\.[a-z0-9](?:[-a-z0-9]*[a-z0-9])?)*", value)):
        raise argparse.ArgumentTypeError("expected a Kubernetes resource name")
    return value


def namespace_name(value):
    resource_name(value)
    if "." in value or len(value) > 63:
        raise argparse.ArgumentTypeError("expected a namespace DNS label")
    return value


def run_oc(args):
    try:
        result = subprocess.run(
            ["oc", "--request-timeout=10s", *args],
            capture_output=True, text=True, timeout=15, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result


def exists(resource, name, namespace=None):
    args = ["get", resource, name, "--ignore-not-found", "-o", "name"]
    if namespace:
        args += ["--namespace", namespace]
    result = run_oc(args)
    if result is None or result.returncode != 0:
        return "ERROR"
    return "PASS" if result.stdout.strip() else "ABSENT"


def allowed(verb, resource, namespace):
    result = run_oc(["auth", "can-i", verb, resource, "--namespace", namespace])
    if result is None:
        return "ERROR"
    answer = result.stdout.strip().lower()
    if result.returncode == 0 and answer == "yes":
        return "PASS"
    if result.returncode in (0, 1) and answer == "no":
        return "DENIED"
    return "ERROR"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--namespace", required=True, type=namespace_name)
    parser.add_argument("--model-secret", required=True, type=resource_name)
    parser.add_argument("--pull-secret", action="append", default=[], type=resource_name,
                        help="existing image pull Secret; repeat for multiple names")
    parser.add_argument("--no-route", action="store_true",
                        help="match chart route.enabled=false")
    args = parser.parse_args(argv)
    failed = False

    def report(status, label):
        nonlocal failed
        failed |= status != "PASS"
        print(f"{status}: {label}")

    report(exists("namespace", args.namespace), "namespace exists")
    resources = CHART_RESOURCES + (() if args.no_route else ("routes.route.openshift.io",))
    for resource in resources:
        for verb in CHART_VERBS:
            report(allowed(verb, resource, args.namespace), f"can-i {verb} {resource}")
    for verb in HELM_SECRET_VERBS:
        report(allowed(verb, "secrets", args.namespace), f"can-i {verb} secrets (Helm storage)")
    for verb, resource in WAIT_PERMISSIONS:
        report(allowed(verb, resource, args.namespace), f"can-i {verb} {resource} (Helm wait)")
    report(exists("secret", args.model_secret, args.namespace), "model Secret exists (name only)")
    for index, name in enumerate(dict.fromkeys(args.pull_secret), 1):
        report(exists("secret", name, args.namespace), f"pull Secret {index} exists (name only)")
    print("Limited readiness check only: does not prove registry/model reachability "
          "or an independent successful installation.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
