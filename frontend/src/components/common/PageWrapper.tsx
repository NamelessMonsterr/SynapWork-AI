import type { ReactNode } from "react";

interface Props {
  children: ReactNode;
  className?: string;
  title?: string;
}

export function PageWrapper({ children, className }: Props) {
  return <div className={className}>{children}</div>;
}

export function StaggerContainer({ children, className }: Props) {
  return <div className={className}>{children}</div>;
}

export function StaggerItem({ children, className }: Props) {
  return <div className={className}>{children}</div>;
}

export function FadeIn({ children, className }: Props & { delay?: number }) {
  return <div className={className}>{children}</div>;
}
