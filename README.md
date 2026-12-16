# DMSE website (www.dmse.ca)

The new dmse.ca site, which will replace Squarespace. Started 2026-12-16.

There's no website builder to log in to. Each page is a text file in `content/`, and `build.py` turns those files into the finished site in `public/`. To change a page, edit its file (or ask Claude to) and rebuild.

```
content/                one Markdown file per page; the file path is the web address
  index.md              home page (service cards are listed at the top of this file)
  surveying.md          -> /surveying/
  careers.md            -> /careers/ (lists every job page in content/careers/ automatically)
  careers/<job>.md      one file per open job; delete the file, or add `closed: true`, to close it
  quote.md, contact.md, about-us.md, thanks.md, 404.md ...
site.yaml               phone, email, offices, hours, menu: shown on every page
templates/              page layouts (HTML with {{ }} placeholders)
static/                 copied into the site as is: styles.css, images/, _redirects, icons
static/images/          logo, link-preview image (og.png), contour pattern, page photos
build.py                builds public/ (python build.py), or previews it (python build.py --serve)
public/                 the built site. Never edit it: it's rebuilt from scratch each time
netlify.toml            hosting settings
requirements.txt        Python packages the build needs (jinja2, markdown, pyyaml)
```

## The settings at the top of a page

```yaml
---
title: Surveying                      # browser tab and search results
description: One or two sentences ... # search result snippet (about 150 characters)
heading: ...                          # big heading, if it's different from the title
lead: ...                             # line under the heading
image: /images/surveying-hero.jpg     # photo behind the heading; leave it empty for the contour pattern
hero_button: [Get a quote, /quote/]   # button under the heading
hero_small: true                      # shorter banner, for small pages
back: [Surveying, /surveying/]        # "← Surveying" link above the text
layout: page.html                     # the default; also home, careers, job, contact, quote
no_cta: true                          # hides the "Tell us about your project" band
noindex: true                         # keeps the page out of search results and the sitemap
---
```

## Photos

Put photos in `static/images/`, about 2000 px wide and saved as JPG at about 80% quality, so each is under 400 KB. Then set `image:` on the page, or on the service card in `index.md`. Use only photos DMSE took, or ones it has the rights to. Anyone whose face can be recognized should be OK with appearing.

## Preview

```
python build.py --serve
```

Then open http://localhost:8040. The site is rebuilt each time a page loads.

## Old addresses

`static/_redirects` sends the old Squarespace addresses to the new ones, such as `/new-brunswick-land-surveyor` to `/careers/new-brunswick-land-surveyor/`, so links and search results keep working.

## The quote form

The form uses Netlify Forms for now, the same as Clearfield Septic: Netlify emails each request. Later it will send requests into DMSE Mapping as part of the quote pipeline.

## Going live (not done yet)

1. Done 2026-12-16. The repository is public: github.com/Don-More-Surveys-Engineering-Ltd/dmse-website. It has to be public, because Netlify's free plan won't build private repositories owned by an organization. Netlify project `dmse-website` is in Andrew's Netlify team, and each push to `main` rebuilds it. The preview, https://dmse-website.netlify.app, was made Public on 2026-12-16 so staff can review it. Search engines are told to skip it (noindex + robots.txt).
2. Check the Netlify preview address page by page against the live site.
3. Done 2026-12-16. Form detection is on. The `quote` form emails info@dmse.ca (the General inquiries group) with the subject "Quote request from dmse.ca". A test request arrived. Requests are also listed in Netlify under Forms → Submissions.
4. Move DNS: point `dmse.ca` and `www.dmse.ca` at Netlify.
   - The domain and its DNS are in Squarespace (Domains), as of 2026-12-16. Change only the `dmse.ca` A records (now Squarespace's 198.185.159.x / 198.49.23.x) and the `www` CNAME (now ext-sq.squarespace.com).
   - Save a copy of all records first.
   - Leave everything else exactly as it is: the MX records (Google), SPF, and the Google, Microsoft and 1Password verification TXT records. Email isn't affected.
   - When cancelling Squarespace, cancel the website plan only, not the domain. If the domain lapses, email stops.
5. After www.dmse.ca is the primary domain in Netlify, trigger one more build (push any change). The preview build adds "noindex" and blocks crawlers while Netlify's address ends in .netlify.app. Check that https://www.dmse.ca/robots.txt says `Allow: /`.
6. In Google Search Console, submit `https://www.dmse.ca/sitemap.xml`.
7. Cancel Squarespace only once the new site has run well for a few weeks.

## Where the photos came from

All of them are from `G:\Shared drives\Support\Field Crew - Photo Gallery\`. They were resized, and their location data was removed.

| Site file | Original | Notes |
|---|---|---|
| home.jpg | PXL_20240318_110628355.jpg | GNSS on the Saint John harbour boardwalk |
| surveying.jpg | IMG_9342.jpeg | Rover on a Fundy cliff top |
| engineering.jpg | PXL_20241101_134342036.jpg | Concrete pour; small workers and the pump company's name are visible |
| geomatics.jpg | IMG_5506.jpeg | GNSS base above the river; the yard is cropped out |
| planning.jpg | IMG_0899.JPG | Fence line and valley (panorama crop) |
| land-development.jpg | PXL_20240408_230317244.jpg | Receiver over earthworks at sunset |
| municipal-support.jpg | IMG_9985.jpeg | Wind turbine and road |
| wildfire-resiliency.jpg | IMG_1264.JPG | Cut-over forest above the Bay of Fundy |
| about.jpg | 4860512328098161338.jpg | Fundy coast |
| careers.jpg | PXL_20240822_141402216.jpg | Rover under the forest canopy |

There are more in that folder, including crew photos (they need the people's OK) and six HEIC files that haven't been looked at yet.
