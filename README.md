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

`security/site-review.mdx` has a PDF version at `public/downloads/aitrium-site-it-privacy-review.pdf`, for sending to sites (Mintlify does not serve PDFs on our plan, so the page links to a public copy in Google Cloud Storage). Re-render it whenever the page changes, and on every AitriumOS release:

1. Update the line `Covers AitriumOS <version> · Updated <date>` on the page. The PDF cover takes its version and date from it.
2. Run `scripts/render-site-review-pdf` (Python 3 standard library and a local Google Chrome; set `CHROME_PATH` if Chrome is elsewhere).
3. Commit the page and the PDF together.
4. Upload the PDF to the public bucket (project `newleaf-portal`), replacing the existing file so the page link stays the same:
   ```bash
   gcloud storage cp public/downloads/aitrium-site-it-privacy-review.pdf gs://aitrium-docs-downloads/aitrium-site-it-privacy-review.pdf --cache-control="public, max-age=300" --content-type=application/pdf
   ```
   The bucket is public and holds only this file. Never put anything else in it.

There is one PDF for all sites; it names no site or trial. Chrome runs offline: the page is self-contained and network requests are blocked.

The PDF uses the Aitrium logo from `logo/light.svg` and the Inter typeface vendored in `scripts/assets/fonts/` (SIL Open Font License 1.1, `OFL.txt`), both embedded as `data:` URIs. It opens with a contents list linking to each section and carries PDF bookmarks for the headings.

Write the date on the page in US format, for example `December 18, 2026`.
