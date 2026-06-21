import re

import kopf

GROUP = "julnicolas.eu"
VERSION = "v1"
PLURAL = "composedstaticsecrets"


def _parse_interval_seconds(interval: str) -> float:
    """Parse a duration string ('3m', '30s', '1h') into seconds."""
    match = re.fullmatch(r"(\d+)(s|m|h)", interval.strip())
    if not match:
        return 60.0
    value, unit = int(match.group(1)), match.group(2)
    return float(value * {"s": 1, "m": 60, "h": 3600}[unit])


@kopf.on.create(GROUP, VERSION, PLURAL)
def on_create(spec, name, namespace, logger, **kwargs):
    logger.info("ComposedStaticSecret created: %s/%s", namespace, name)
    _reconcile(spec, name, namespace, logger)


@kopf.on.update(GROUP, VERSION, PLURAL)
def on_update(spec, name, namespace, logger, **kwargs):
    logger.info("ComposedStaticSecret updated: %s/%s", namespace, name)
    _reconcile(spec, name, namespace, logger)


@kopf.on.delete(GROUP, VERSION, PLURAL)
def on_delete(spec, name, namespace, logger, **kwargs):
    logger.info("ComposedStaticSecret deleted: %s/%s — cleaning up", namespace, name)
    output_name = spec.get("output", {}).get("name")
    if output_name:
        logger.info("Would delete Secret %s/%s", namespace, output_name)
        # TODO: delete the generated Kubernetes Secret
        #   api = kubernetes.client.CoreV1Api()
        #   api.delete_namespaced_secret(name=output_name, namespace=namespace)


# Fires every 60 s; checks spec.interval inside to decide whether to act.
@kopf.on.timer(GROUP, VERSION, PLURAL, interval=60.0)
def on_timer(spec, name, namespace, logger, **kwargs):
    interval_str = spec.get("interval", "1m")
    logger.debug(
        "Timer tick for %s/%s (spec interval: %s)", namespace, name, interval_str
    )
    _reconcile(spec, name, namespace, logger)


def _reconcile(spec, name, namespace, logger):
    backend = spec.get("backend")
    inputs = spec.get("inputs", {})
    from_dir = inputs.get("fromDir", {})
    output = spec.get("output", {})

    logger.info(
        "Reconciling %s/%s — backend=%s path=%s output=%s",
        namespace,
        name,
        backend,
        from_dir.get("path"),
        output.get("name"),
    )

    # TODO: connect to the backend (spec.backend) and list secrets at spec.inputs.fromDir.path
    # TODO: apply filterOutItemFields and parentKey transformations to each item
    # TODO: serialise the payload as spec.output.format (json or txt)
    # TODO: create or patch the Kubernetes Secret:
    #   namespace=namespace, name=spec.output.name, data={spec.output.key: <payload>}
