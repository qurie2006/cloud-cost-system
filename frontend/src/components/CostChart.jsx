import { LineChart, Line, XAxis, YAxis, Tooltip } from "recharts";

export default function CostChart({ history }) {

  const maxCost = Math.max(...history.map(d => d.Cost || 0));

  const data = history.map(d => ({
    ...d,
    normalizedCost: maxCost ? d.Cost / maxCost : 0
  }));

  return (
    <div style={{ marginTop: "40px" }}>
      <h2>Cost Trend</h2>

      <LineChart width={700} height={350} data={data}>
        <XAxis dataKey="epoch" />
        <YAxis domain={[0, 1]} />
        <Tooltip />

        <Line 
          type="monotone" 
          dataKey="normalizedCost" 
          stroke="#8884d8" 
          strokeWidth={3}
          dot={false}   
        />
      </LineChart>
    </div>
  );
}