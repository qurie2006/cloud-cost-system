export default function HistoryTable({history}){

return(
<div style={{marginTop:"40px"}}>

<h2>Optimization History</h2>

<table style={{
width:"100%",
background:"#111827",
borderRadius:"10px"
}}>

<thead>
<tr>
<th>Epoch</th>
<th>Cost</th>
<th>Fitness</th>
<th>Anomaly</th>
<th>Servers</th>
</tr>
</thead>

<tbody>
{history.slice(-10).reverse().map((row,i)=>(
<tr key={i}>
<td>{row.epoch}</td>
<td>{row.Cost.toFixed(3)}</td>
<td>{row.fitness.toFixed(3)}</td>
<td>{row.anomaly_total.toFixed(3)}</td>
<td>{row.n_servers.toFixed(2)}</td>
</tr>
))}
</tbody>

</table>

</div>
);
}