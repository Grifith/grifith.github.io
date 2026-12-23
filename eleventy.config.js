// Eleventy configuration: reads from src/, writes static files to _site/.
import { feedPlugin } from "@11ty/eleventy-plugin-rss";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
const WORDS_PER_MINUTE = 230;

function stripHtml(html = "") {
  return String(html)
    .replace(/<(script|style)[\s\S]*?<\/\1>/gi, " ")
    .replace(/<[^>]+>/g, " ");
}

export default function (eleventyConfig) {
  // Atom feed of published posts at /feed.xml (drafts are already excluded).
  eleventyConfig.addPlugin(feedPlugin, {
    type: "atom",
    outputPath: "/feed.xml",
    collection: { name: "feedPosts", limit: 20 },
    metadata: {
      language: "en",
      title: "Grifith Mathew",
      subtitle: "Data platforms, AI systems and agentic engineering.",
      base: "https://grifithmathew.com/",
      author: { name: "Grifith Mathew" },
    },
  });

  // Static assets (CSS, SVG diagrams, images) are copied as-is.
  eleventyConfig.addPassthroughCopy("src/assets");
  eleventyConfig.addPassthroughCopy({ "src/favicon.svg": "favicon.svg" });

  // Drafts (front matter `draft: true`) appear in `npm start` previews but are
  // left out of production builds entirely (no page, no collection entry).
  eleventyConfig.addPreprocessor("drafts", "*", (data) => {
    if (data.draft && process.env.ELEVENTY_RUN_MODE === "build" && !process.env.DRAFTS) return false;
  });

  // All Markdown files in src/posts, newest first.
  eleventyConfig.addCollection("posts", (collectionApi) =>
    collectionApi.getFilteredByGlob("src/posts/*.md").sort((a, b) => b.date - a.date)
  );

  // Oldest first: the feed plugin reverses this itself (newest entry first).
  eleventyConfig.addCollection("feedPosts", (collectionApi) =>
    collectionApi.getFilteredByGlob("src/posts/*.md").sort((a, b) => a.date - b.date)
  );

  // Dates are written as plain YYYY-MM-DD in front matter, so format in UTC
  // to avoid off-by-one days in other time zones.
  eleventyConfig.addFilter("readableDate", (date) =>
    new Intl.DateTimeFormat("en-GB", {
      day: "numeric",
      month: "long",
      year: "numeric",
      timeZone: "UTC",
    }).format(date)
  );
  eleventyConfig.addFilter("isoDate", (date) => date.toISOString().slice(0, 10));

  // Compact date for the blog index, e.g. "Dec 23 2026".
  eleventyConfig.addFilter("shortDate", (date) => {
    const month = new Intl.DateTimeFormat("en-US", { month: "short", timeZone: "UTC" }).format(date);
    const day = String(date.getUTCDate()).padStart(2, "0");
    return `${month} ${day} ${date.getUTCFullYear()}`;
  });

  eleventyConfig.addFilter("readingTime", (content) => {
    const words = stripHtml(content).split(/\s+/).filter(Boolean).length;
    const minutes = Math.max(1, Math.round(words / WORDS_PER_MINUTE));
    return `${minutes} min read`;
  });

  // Fingerprint for the stylesheet URL: changes whenever style.css changes,
  // so browsers never combine new HTML with a stale cached stylesheet.
  eleventyConfig.addGlobalData("cssVersion", () =>
    createHash("sha256").update(readFileSync("src/assets/css/style.css")).digest("hex").slice(0, 10)
  );

  eleventyConfig.addGlobalData("year", () => new Date().getUTCFullYear());

  eleventyConfig.addFilter("limit", (arr = [], n = 5) => arr.slice(0, n));

  // Absolute URL helper for share links and feeds.
  eleventyConfig.addFilter("absoluteUrl", (path, base) => new URL(path, base).href);

  // Featured LinkedIn links that aren't (yet) republished on the blog.
  eleventyConfig.addFilter("notOnBlog", (items = [], posts = []) => {
    const onBlog = new Set(posts.map((p) => (p.data.originalUrl || "").replace(/\/$/, "")));
    return items.filter((i) => !onBlog.has(i.url.replace(/\/$/, "")));
  });

  // Other posts, excluding the current one (fallback for "Related reading").
  eleventyConfig.addFilter("otherPosts", (posts = [], currentUrl) =>
    posts.filter((p) => p.url !== currentUrl)
  );

  return {
    dir: {
      input: "src",
      output: "_site",
      includes: "_includes",
      data: "_data",
    },
    markdownTemplateEngine: "njk",
    htmlTemplateEngine: "njk",
    templateFormats: ["md", "njk", "html"],
  };
}
