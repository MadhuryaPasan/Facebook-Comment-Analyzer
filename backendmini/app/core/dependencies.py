from typing import Annotated

from fastapi import Depends, Request

from backendmini.libs.meta_graph_client import GraphClient


def get_graph_client(request: Request) -> GraphClient:
    return request.app.state.graph_client


GraphClientDependency = Annotated[GraphClient, Depends(get_graph_client)]
