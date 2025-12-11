import React from "react";
import { Tag } from "antd";
import methodColors from "../utils/methodColors";

const MethodTag = ({ method }) => {
  const color = methodColors[method] || "#999"; // fallback gray
  return (
    <Tag color={color} style={{ fontWeight: "bold" }}>
      {method}
    </Tag>
  );
};

export default MethodTag;
