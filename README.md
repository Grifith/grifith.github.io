# grifith.github.io

Personal tech blog, built with [Eleventy](https://www.11ty.dev/) and deployed to GitHub Pages.

## Develop

```sh
npm install
npm start          # dev server with live reload at http://localhost:8080
npm run build      # build static site into _site/
```

## Write a post

Add a Markdown file to `src/posts/` named `YYYY-MM-DD-slug.md`:

```yaml
---
title: "Post title"
date: 2026-12-21
summary: "One or two sentences shown on the homepage."
tldr: "Optional bolded lead-in; falls back to summary."
tags: [topic]
related:               # optional; defaults to other recent posts
  - title: "Some article"
    url: "https://example.com"
---
```

It will be published at `/blog/slug/`. Put SVG diagrams in `src/assets/images/` and embed them with:

```html
<figure class="diagram">
  <img src="/assets/images/name.svg" alt="Describe the diagram">
  <figcaption>Caption</figcaption>
</figure>
```

## Structure

```
src/
  _data/site.json          site title, URL, author, nav
  _includes/base.njk       page shell
  _includes/post.njk       post layout (title, date, reading time, TL;DR, footer)
  _includes/partials/      nav, post list, post footer
  assets/css/style.css     the only stylesheet
  assets/images/           SVG diagrams
  posts/                   Markdown posts
  index.njk, blog.njk      homepage and archive
.github/workflows/deploy.yml   build + deploy on push to main
```

## Deploy

Every push to `main` runs `.github/workflows/deploy.yml`, which builds `_site/` and deploys it with the official GitHub Pages actions. In the repository settings, **Settings → Pages → Source** must be set to **GitHub Actions**.

## Newsletter

The signup form in `src/_includes/partials/post-footer.njk` is a placeholder. Point its `action` at a provider, such as Buttondown, and remove `disabled` from the button.
