import { useEffect, useState } from "react";
import axios from "axios";
import StatCard from "./components/StatCard";
import CostChart from "./components/CostChart";
import HistoryTable from "./components/HistoryTable";

export default function Dashboard(){

  const [data,setData]=useState(null);

  const fetchData = async () => {
    try {
        const res = await axios.get("https://cloud-cost-system.onrender.com/api/dashboard");
        console.log("API DATA:", res.data); 
        setData(res.data);
    } catch (err) {
        console.error("API ERROR:", err);
    }
    };

  useEffect(()=>{
      fetchData();
      const interval=setInterval(fetchData,3000);
      return ()=>clearInterval(interval);
  },[]);

  if(!data) return <h2>Waiting for backend data...</h2>;

  return(
    <div style={{padding:"30px"}}>

      <h1>Cloud Cost Intelligence Dashboard</h1>

      <div style={{
        display:"grid",
        gridTemplateColumns:"repeat(4,1fr)",
        gap:"20px",
        marginTop:"20px"
      }}>
        <StatCard title="Optimizations" value={data.summary.total_runs}/>
        <StatCard title="Avg Cost" value={(data.summary?.avg_cost || 0).toFixed(3)}/>
        <StatCard title="Avg Fitness" value={(data.summary?.avg_fitness || 0).toFixed(3)}/>
        <StatCard title="Max Anomaly" value={(data.summary?.max_anomaly || 0).toFixed(3)}/>
      </div>

      <CostChart history={data.history || []}/>

      <HistoryTable history={data.history}/>
    </div>
  );
}