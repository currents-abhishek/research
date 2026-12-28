import { getCollection, type CollectionEntry } from "astro:content"

export const SITE = "https://acme.bot"
export const BASE = import.meta.env.BASE_URL.replace(/\/$/, "") // "/research"

/** Assets keep their exact path; only page routes get the trailing slash. */
const isFile = (p: string) => /\.[^/]+$/.test(p)

/**
 * Root-relative path under the base, always trailing-slashed for page routes:
 * path("") → "/research/", path("foo") → "/research/foo/".
 * Files are left alone: path("rss.xml") → "/research/rss.xml".
 */
export const path = (p = "") => {
  const clean = p.replace(/^\//, "").replace(/\/$/, "")
  if (!clean) return `${BASE}/`
  return isFile(clean) ? `${BASE}/${clean}` : `${BASE}/${clean}/`
}
/** Absolute URL under the base. */
export const absolute = (p = "") => `${SITE}${path(p)}`

// The pixel logo, dark variant (this site is dark only). Copied from frontend-agents
// public/logo; bundled because acme.bot does not serve the new files yet. The synced
// WordPress chrome still points at the old logo, so header and footer swap it in here.
// Size is the SVG's viewBox: only the aspect ratio matters, CSS sets the height.
const OLD_LOGO = "https://acme.bot/logo/logo-small-wide.svg"
const LOGO_SIZE = 'width="314" height="52"'
export const withLogo = (html: string, imgClass: string) =>
  html.replaceAll(OLD_LOGO, path("logo/lockup-dark.svg")).replace(`class="${imgClass}"`, `class="${imgClass}" ${LOGO_SIZE}`)

export type Research = CollectionEntry<"research">

export async function publishedResearch(): Promise<Research[]> {
  const all = await getCollection("research", ({ data }) => !data.draft)
  return all.sort((a, b) => b.data.publishDate.valueOf() - a.data.publishDate.valueOf())
}

/** Blog parity: max(1, ceil(words / 250)) — acmebot-toolkit.php `_acmebot_read_time`. */
export function readingTime(entry: Research): number {
  if (entry.data.readingTime) return entry.data.readingTime
  const text = (entry.body ?? "")
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/[#>*_`|\-]+/g, " ")
  const words = text.split(/\s+/).filter(Boolean).length
  return Math.max(1, Math.ceil(words / 250))
}

export const fmtDate = (d: Date) =>
  d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" })
export const isoDate = (d: Date) => d.toISOString().slice(0, 10)
