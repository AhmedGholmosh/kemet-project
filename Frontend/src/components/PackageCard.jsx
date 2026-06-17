function PackageCard({ item }) {
  return (
    <div className="package-card">
      <img src={item.image} alt={item.title} />

      <div className="card-body">
        <h3>{item.title}</h3>
        <p className="location">{item.location}</p>
        <p className="price">${item.price}</p>
      </div>
    </div>
  );
}

export default PackageCard;