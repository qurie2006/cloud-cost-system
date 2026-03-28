import {
 LineChart, Line, XAxis, YAxis,
 Tooltip, CartesianGrid, ResponsiveContainer
} from "recharts";

export default function CostChart({history}){

return(
<div style={{marginTop:"40px"}}>
<h2>Cost Trend</h2>

<ResponsiveContainer width="100%" height={300}>
<LineChart data={history}>
<CartesianGrid strokeDasharray="3 3"/>
<XAxis dataKey="epoch"/>
<YAxis/>
<Tooltip/>

<Line type="monotone" dataKey="Cost" stroke="#00ffd0"/>
<Line type="monotone" dataKey="fitness" stroke="#ff7af6"/>
</LineChart>
</ResponsiveContainer>

</div>
);
}