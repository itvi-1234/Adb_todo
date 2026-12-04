export function Alert({ id, children }) {
  return (
    <div id={id} className="alert" role="alert">
      {children}
    </div>
  );
}
