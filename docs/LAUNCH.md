# Moving to the final domain

The site runs on a subdomain until launch. This is the order for the move. The switch in step 2 was tried on a copy and built with no errors.

1. Add the new domain and its `www` form to the Vercel project `wheelguru`. Set the DNS records Vercel shows. Use DNS records, not the registrar's "Forwarding", which can drop the page part of an address.
2. In `site.json` set `site_url` to the new domain, take it out of `other_own_hosts` and put the subdomain in. Then run:

   ```bash
   python3 tools/gen/validate.py --langs en,hi,bn
   python3 tools/gen/build.py
   python3 tools/og/render.py --all
   python3 tools/gen/check.py
   ```

   `--all` redraws every share image, because the address is printed on them. The build stops if the old host is left anywhere.
3. Publish and check the new domain first.
4. Only then, in the Vercel project's domain settings, set the subdomain to redirect permanently (308) to the new domain. Keep it for at least a year. Do not redirect the other way before launch: browsers remember permanent redirects.
5. Test every address in `docs/url-map.txt` on the new domain, with and without `.html`.
6. In Search Console, verify both hosts, submit the new `sitemap.xml`, and use Change of Address if it offers it.
7. Update the links on the sites that point here.

## Before turning ads on

- `ads` in `site.json` turns AdSense on for every page. Check that the hosting plan allows commercial use first.
- Replace any bike photo you do not have the right to use. Deleting a file from `static/assets/img/` brings back the drawing.

## Every few months

Prices are only as good as the date beside them. `validate.py` warns when a check gets old. Recheck the price, change `price`, `seen` and `checked` together, then build and publish.
