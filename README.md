# Mintlify Starter Kit

Click on `Use this template` to copy the Mintlify starter kit. The starter kit contains examples including

- Guide pages
- Navigation
- Customizations
- API Reference pages
- Use of popular components

### Development

Install the [Mintlify CLI](https://www.npmjs.com/package/mintlify) to preview the documentation changes locally. To install, use the following command

```
npm i -g mintlify
```

Run the following command at the root of your documentation (where mint.json is)

```
mintlify dev
```

### Publishing Changes

Install our Github App to auto propagate changes from your repo to your deployment. Changes will be deployed to production automatically after pushing to the default branch. Find the link to install on your dashboard. 

#### Troubleshooting

- Mintlify dev isn't running - Run `mintlify install` it'll re-install dependencies.
- Page loads as a 404 - Make sure you are running in a folder with `mint.json`

### Site IT & Privacy Review PDF

`security/site-review.mdx` has a PDF version at `public/downloads/aitrium-site-it-privacy-review.pdf`, for sending to sites (Mintlify does not serve PDFs on our plan, so the page does not link to it). Re-render it whenever the page changes, and on every AitriumOS release:

1. Update the line `Covers AitriumOS <version> · Updated <date> · [Download as PDF](...)` on the page. The PDF cover takes its version and date from it.
2. Run `scripts/render-site-review-pdf` (Python 3 standard library and a local Google Chrome; set `CHROME_PATH` if Chrome is elsewhere).
3. Commit the page and the PDF together.

For a copy addressed to one site, add `--site "Site name"`, optionally `--trial "Trial"`, and an explicit `--out <path>`. The script requires `--out` for these copies and refuses to write them under `public/`, so they are never published. Chrome runs offline: the page is self-contained and network requests are blocked.

The PDF uses the Aitrium logo from `logo/light.svg` and the Inter typeface vendored in `scripts/assets/fonts/` (SIL Open Font License 1.1, `OFL.txt`), both embedded as `data:` URIs. It opens with a contents list linking to each section and carries PDF bookmarks for the headings.

Write the date on the page in US format, for example `December 18, 2026`.
