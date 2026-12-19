import type { MetadataRoute } from "next";
import { industries } from "@content/industries";
import { services } from "@content/services";

const base = "https://controls-d-automation.vercel.app";

export default function sitemap(): MetadataRoute.Sitemap {
  const staticRoutes = [
    "",
    "/services",
    "/platforms",
    "/industries",
    "/partners",
    "/faq",
    "/about",
    "/contact",
    "/quote",
  ].map((path) => ({
    url: `${base}${path}`,
    lastModified: new Date(),
  }));

  const serviceRoutes = services.map((service) => ({
    url: `${base}/services/${service.slug}`,
    lastModified: new Date(),
  }));

  const industryRoutes = industries.map((industry) => ({
    url: `${base}/industries/${industry.slug}`,
    lastModified: new Date(),
  }));

  return [
    ...staticRoutes,
    ...serviceRoutes,
    ...industryRoutes,
  ];
}
