export default function HistoryTable({ history }) {
  return (
    <table border="1" style={{ marginTop: "40px", width: "100%" }}>
      <thead>
        <tr>
          <th>Epoch</th>
          <th>Cost</th>
          <th>Anomaly</th>
          <th>Fitness</th>
        </tr>
      </thead>
      <tbody>
        {history.map((row, i) => (
          <tr key={i}>
            <td>{row.epoch}</td>
            <td>{row.Cost}</td>
            <td>{row.anomaly_total}</td>
            <td>{row.fitness}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}