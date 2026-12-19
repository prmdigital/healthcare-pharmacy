# Healthcare Pharmacy website

Static website for Healthcare Pharmacy, 13352 Old Yale Road, Surrey, BC.

**Live site:** https://prmdigital.github.io/healthcare-pharmacy/ (GitHub Pages, published from the `main` branch root; every push to `main` updates it within a minute or two)

## Pages

| Page | File |
|---|---|
| Home | `index.html` |
| All services | `services.html` |
| New prescription (photo upload) | `new-prescription.html` |
| Refill request | `refill-prescription.html` |
| Transfer request | `transfer-prescription.html` |
| Minor ailments & contraception | `minor-ailments.html` |
| Vaccination clinic | `vaccinations.html` |
| Location, hours & contact | `contact.html` |

## Editing

Edit the files in `src/`, not the generated `.html` files in the root:

- `src/pages/*.html`: the content of each page (title and description in the comment at the top)
- `src/partials/header.html`, `footer.html`, `layout.html`: shared across every page
- `css/styles.css` and `js/main.js` are used as they are

Then rebuild:

```
python build.py
```

The build updates the pages in the project root (used by GitHub Pages) and also writes `dist/`, a clean folder with only the website files. Upload the contents of `dist/` to any other web host.

## Run it on your computer

Double-click `start-site.bat`. It builds the site, opens it in your browser at http://127.0.0.1:8080 and keeps running until you close its window.

## Online forms

The forms (new prescription, refill, transfer, minor ailment, vaccination, contact) need a form service to receive submissions, because the site has no server of its own. Set `FORM_ENDPOINT` at the top of `js/main.js` to that service's URL. Until it is set, submitting a form asks the visitor to call the pharmacy instead.

Patients send health information through these forms, so choose a service and storage that meet BC privacy requirements (PIPA) before switching them on.

## Photos

The photos are free Unsplash images loaded from images.unsplash.com. Photos of the actual store, counter and staff will look better and build more trust: replace the `src` of each `<img>` in `src/pages/` with files in `assets/`.

## Business details to confirm

Address, phone, fax and hours come from the pharmacy's public directory listing. Confirm them, along with the delivery area and the services offered, before launch.
