import Link from "next/link";
import { Reveal } from "./Reveal";

export function CtaBand({
  title = "Ready to discuss your control system?",
  body = "Tell us about your PLC, HMI, or SCADA challenge—new development, updates, or a migration. We’ll help you plan the next step.",
  primaryHref = "/quote",
  primaryLabel = "Request a consultation",
  secondaryHref,
  secondaryLabel,
}: {
  title?: string;
  body?: string;
  primaryHref?: string;
  primaryLabel?: string;
  secondaryHref?: string;
  secondaryLabel?: string;
}) {
  return (
    <section className="section pt-0">
      <Reveal>
        <div className="site-wrap relative overflow-hidden rounded-xl border-t-2 border-sun bg-gradient-to-br from-navy via-[#0d3249] to-royal px-6 py-10 text-white shadow-[0_20px_50px_rgba(8,26,43,0.18)] sm:px-10">
          <div className="pointer-events-none absolute inset-0 circuit-grid opacity-20" />
          <div className="relative max-w-2xl">
            <h2 className="text-3xl text-white sm:text-4xl">{title}</h2>
            <p className="mt-3 text-base text-silver">{body}</p>
            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                href={primaryHref}
                className="btn bg-white hover:bg-mist"
                style={{ color: "var(--navy)" }}
              >
                {primaryLabel}
              </Link>
              {secondaryHref && secondaryLabel ? (
                <Link
                  href={secondaryHref}
                  className="btn border border-white/35 text-white hover:bg-white/10"
                >
                  {secondaryLabel}
                </Link>
              ) : null}
            </div>
          </div>
        </div>
      </Reveal>
    </section>
  );
}
