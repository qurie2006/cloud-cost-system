import { useEffect, useState } from "react";
import axios from "axios";
import StatCard from "./components/StatCard";
import CostChart from "./components/CostChart";
import HistoryTable from "./components/HistoryTable";

export default function Dashboard(){

  const [data,setData]=useState(null);

  const fetchData = async()=>{
      const res = await axios.get(
        "http://localhost:5000/api/dashboard"
      );
      setData(res.data);
  };

  useEffect(()=>{
      fetchData();
      const interval=setInterval(fetchData,3000);
      return ()=>clearInterval(interval);
  },[]);

  if(!data) return <h2>Loading...</h2>;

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
        <StatCard title="Avg Cost" value={data.summary.avg_cost.toFixed(3)}/>
        <StatCard title="Avg Fitness" value={data.summary.avg_fitness.toFixed(3)}/>
        <StatCard title="Max Anomaly" value={data.summary.max_anomaly.toFixed(3)}/>
      </div>

      <CostChart history={data.history}/>

      <HistoryTable history={data.history}/>
    </div>
  );
}