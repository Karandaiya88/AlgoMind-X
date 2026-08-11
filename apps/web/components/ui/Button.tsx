interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary";
}

/**
 * Button — rectangular with a small radius (lab-equipment control label
 * feel, not a soft rounded-full SaaS pill), mono uppercase labels.
 */
export default function Button({ variant = "primary", className = "", children, ...props }: ButtonProps) {
  const base =
    "font-mono text-xs uppercase tracking-wide px-4 py-2 rounded-sm transition-colors disabled:opacity-40 disabled:cursor-not-allowed";
  const variants = {
    primary: "bg-signal text-ink hover:bg-signal-bright font-semibold",
    secondary: "border border-rule text-chalk hover:border-signal hover:text-signal",
  };
  return (
    <button className={`${base} ${variants[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
}
