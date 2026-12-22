"""A small subnet calculator API: the workload this project builds and deploys."""

import ipaddress
import os
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="Subnet API", version="0.1.0")


class SubnetInfo(BaseModel):
    network: str
    netmask: str
    ip_version: int
    total_addresses: str  # text, because IPv6 counts exceed JavaScript's safe integers
    is_private: bool


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/version")
def version() -> dict[str, str]:
    """Report the running commit, so a deployment can be confirmed."""
    return {"commit": os.getenv("GIT_SHA", "dev")}


@app.get("/api/v1/subnet")
def subnet(
    cidr: Annotated[str, Query(max_length=50, examples=["10.0.0.0/24"])],
) -> SubnetInfo:
    try:
        network = ipaddress.ip_network(cidr, strict=False)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid CIDR block") from exc
    return SubnetInfo(
        network=str(network),
        netmask=str(network.netmask),
        ip_version=network.version,
        total_addresses=str(network.num_addresses),
        is_private=network.is_private,
    )
