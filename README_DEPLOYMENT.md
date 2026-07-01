# 8 West IT, LLC Website

This is a basic static website package for https://8westit.com.

## Files included

- `index.html` - main homepage
- `styles.css` - responsive design and brand styling
- `script.js` - mobile menu, scroll header, reveal animations, copyright year
- `404.html` - simple not-found page
- `.htaccess` - HostGator/Apache HTTPS + canonical redirect and basic headers
- `robots.txt` and `sitemap.xml` - basic search engine files
- `site.webmanifest` - lightweight web app metadata
- `assets/` - SVG brand assets

## Upload to HostGator

1. Log in to HostGator cPanel.
2. Open File Manager.
3. Go to the document root for `8westit.com`. Usually this is `public_html`, unless the domain is an addon domain with its own folder.
4. Upload all files and folders from this package into that directory.
5. Make sure `index.html` is in the root of the domain folder.
6. Visit `https://8westit.com`.
7. Test the support portal button. It should open `https://support.8westit.com`.

## Notes

The site is static. No build step, database, WordPress, Node, or other human-made complication is required.

The contact section intentionally avoids hardcoded phone/email details. Add them later when the final 8 West IT contact workflow is ready.
