import { useState, useCallback } from "react"; // 👈 Import useState
import ReactFlow, {
  Background,
  Controls,
  useNodesState,
  useEdgesState,
} from "reactflow";
import "reactflow/dist/style.css";
import dagre from "dagre";

import CodeNode from "./components/CodeNode/CodeNode";
import Sidebar from "./components/SideBar/SideBar"; // 👈 Import the Sidebar
import initialData from "./graph_data.json";

const nodeTypes = { custom: CodeNode };

const dagreGraph = new dagre.graphlib.Graph();
dagreGraph.setDefaultEdgeLabel(() => ({}));

const getLayoutedElements = (nodes, edges) => {
  dagreGraph.setGraph({ rankdir: "TB" });
  nodes.forEach((node) => {
    dagreGraph.setNode(node.id, { width: 300, height: 100 });
  });
  edges.forEach((edge) => dagreGraph.setEdge(edge.source, edge.target));

  dagre.layout(dagreGraph);

  return {
    nodes: nodes.map((node) => {
      const nodeWithPosition = dagreGraph.node(node.id);
      node.position = { x: nodeWithPosition.x, y: nodeWithPosition.y };
      return node;
    }),
    edges,
  };
};

const { nodes: layoutedNodes, edges: layoutedEdges } = getLayoutedElements(
  initialData.nodes,
  initialData.edges
);

export default function App() {
  const [nodes, , onNodesChange] = useNodesState(layoutedNodes);
  const [edges, , onEdgesChange] = useEdgesState(layoutedEdges);

  // 1. New State for the selected node
  const [selectedNode, setSelectedNode] = useState(null);

  // 2. Handler for when a node is clicked
  const onNodeClick = useCallback((event, node) => {
    setSelectedNode(node);
  }, []);

  // 3. Handler to close sidebar
  const closeSidebar = () => setSelectedNode(null);

  return (
    <div style={{ width: "100vw", height: "100vh", position: "relative" }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        onNodeClick={onNodeClick} // 👈 Pass the click handler here!
        fitView
      >
        <Background />
        <Controls />
      </ReactFlow>

      {/* 4. Render Sidebar if a node is selected */}
      <Sidebar node={selectedNode} onClose={closeSidebar} />
    </div>
  );
}
