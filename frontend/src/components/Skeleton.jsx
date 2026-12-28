// Grey shimmering placeholders shown while products load.
export function ProductGridSkeleton({ count = 12 }) {
  return (
    <div className="grid" aria-hidden="true">
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="card">
          <div className="skeleton sk-img" />
          <div className="card-body">
            <div className="skeleton sk-line short" />
            <div className="skeleton sk-line" />
            <div className="skeleton sk-btn" />
          </div>
        </div>
      ))}
    </div>
  )
}

export function ProductDetailSkeleton() {
  return (
    <div className="detail" role="status" aria-label="Đang tải sản phẩm">
      <div className="skeleton sk-img" />
      <div className="sk-stack">
        <div className="skeleton sk-title" />
        <div className="skeleton sk-line short" />
        <div className="skeleton sk-line" />
        <div className="skeleton sk-btn" />
      </div>
    </div>
  )
}
