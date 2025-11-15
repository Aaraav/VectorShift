from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from collections import defaultdict, deque

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Node(BaseModel):
    id: str
    data: Dict[str, Any]

class Edge(BaseModel):
    source: str
    target: str

class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]

def check_dag(nodes: List[Node], edges: List[Edge]) -> bool:
    if not edges:
        return True
    
    node_ids = {node.id for node in nodes}
    in_degree = defaultdict(int)
    adjacency_list = defaultdict(list)
    
    for node in nodes:
        if node.id not in in_degree:
            in_degree[node.id] = 0
    
    for edge in edges:
        if edge.source in node_ids and edge.target in node_ids:
            adjacency_list[edge.source].append(edge.target)
            in_degree[edge.target] += 1
    
    queue = deque([node_id for node_id in node_ids if in_degree[node_id] == 0])
    sorted_count = 0
    
    while queue:
        node = queue.popleft()
        sorted_count += 1
        
        for neighbor in adjacency_list[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    return sorted_count == len(node_ids)

@app.get('/')
def read_root():
    return {'status': 'ok'}

@app.post('/pipelines/parse')
def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)
    is_dag_result = check_dag(pipeline.nodes, pipeline.edges)
    
    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': is_dag_result
    }
