export default function StatCard({title,value}){

return(
<div style={{
    background:"#111827",
    padding:"20px",
    borderRadius:"12px",
    boxShadow:"0 0 10px rgba(0,0,0,0.4)"
}}>
    <h3>{title}</h3>
    <h1>{value}</h1>
</div>
);
}