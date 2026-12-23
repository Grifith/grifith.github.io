# Grifith Mathew

**Writing on data platforms, AI reliability and agentic engineering.**

[grifithmathew.com](https://grifithmathew.com) · [Learn, Share, Grow newsletter](https://www.linkedin.com/newsletters/7296981362241142784/) · [LinkedIn](https://www.linkedin.com/in/grifith-mathew/) · [RSS](https://grifithmathew.com/feed/)

I'm a Data Platform Architect. I design and ship end-to-end data and AI systems, and I write about what it takes to make them reliable in production.

## Featured writing

- [The Dark Factory: Outsource the Thinking, Never the Understanding](https://grifithmathew.com/blog/the-dark-factory/): why understanding, not code generation, is the bottleneck in agentic engineering
- [The Cosmic Divergence: Are We Building Enterprise AI, or Expensive Fossils?](https://grifithmathew.com/blog/the-cosmic-divergence/): enterprise AI architecture versus models that learn at runtime
- [Training Large Language Models: From Foundations to Fine-Tuning](https://grifithmathew.com/blog/training-large-language-models/)

[All posts →](https://grifithmathew.com/blog/)

---

## About this repository

This is the source of [grifithmathew.com](https://grifithmathew.com), a static site built with [Eleventy](https://www.11ty.dev/) and deployed to GitHub Pages.

### Develop

```sh
npm install
npm start          # dev server with live reload at http://localhost:8080
npm run build      # build static site into _site/
```

### Write a post

Add a Markdown file to `src/posts/` named `YYYY-MM-DD-slug.md`. It is published at `/blog/slug/`.

```yaml
---
title: "Post title"
date: 2026-12-21
summary: "One or two sentences shown on the homepage."
tldr: "Optional bolded lead-in shown above the post."
cover: "/assets/images/posts/slug/cover.svg"   # optional
series: "Learn, Share, Grow"                   # optional
tags: [topic]
draft: true            # optional; drafts show in `npm start` but are left out of the build
related:               # optional; defaults to other recent posts
  - title: "Some article"
    url: "https://example.com"
---
```

Drafts are left out of the published site, but a committed draft can still be read in this public repository. Keep private drafts uncommitted.

Put diagrams in `src/assets/images/` and embed them with:

```html
<figure class="diagram">
  <img src="/assets/images/name.svg" alt="Describe the diagram">
  <figcaption>Caption</figcaption>
</figure>
```

To import LinkedIn articles as drafts, run `python3 -I scripts/linkedin-to-md.py <export Articles dir> .`. Keep exports in `.import/`, which is ignored by git.

### Structure

```
src/
  _data/site.json          site title, URL, author, nav
  _data/featured.json      LinkedIn articles shown on the homepage
  _includes/base.njk       page shell
  _includes/post.njk       post layout (title, date, reading time, TL;DR, footer)
  _includes/partials/      nav, post cards, post list, post footer, skills map
  assets/css/style.css     the only stylesheet
  assets/images/           banner, post covers and diagrams
  posts/                   Markdown posts
  index.njk, blog.njk      homepage and archive
scripts/linkedin-to-md.py  LinkedIn article importer
.github/workflows/deploy.yml   build + deploy on push to main
```

### Deploy

Every push to `main` runs `.github/workflows/deploy.yml`, which builds `_site/` and deploys it with the official GitHub Pages actions. **Settings → Pages → Source** must be set to **GitHub Actions**.

## License

The code (templates, styles and scripts) is released under the [MIT License](LICENSE). The written content and images in `src/posts/` and `src/assets/images/` are © Grifith Mathew, all rights reserved. Short quotations with attribution and a link are welcome.
