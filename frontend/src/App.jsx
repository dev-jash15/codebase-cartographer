import { useState, useCallback, useEffect } from "react"; // 👈 Import useState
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

export default function App() {
  // Start with empty nodes/edges
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState(null);

  useEffect(() => {
    fetch("/api/graph")
      .then((res) => res.json())
      .then((data) => {
        // Calculate layout with Dagre
        const { nodes: layoutedNodes, edges: layoutedEdges } =
          getLayoutedElements(data.nodes || [], data.edges || []);
        setNodes(layoutedNodes);
        setEdges(layoutedEdges);
      })
      .catch((err) => console.error("Failed to fetch graph:", err));
  }, []);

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
