# Healthcare Pharmacy website

Static website for Healthcare Pharmacy, 13352 Old Yale Road, Surrey, BC.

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

## Preview locally

```
python -m http.server 8080 --bind 127.0.0.1
```

Then open http://127.0.0.1:8080

## Online forms

The forms (new prescription, refill, transfer, minor ailment, vaccination, contact) need a form service to receive submissions, because the site has no server of its own. Set `FORM_ENDPOINT` at the top of `js/main.js` to that service's URL. Until it is set, submitting a form asks the visitor to call the pharmacy instead.

Patients send health information through these forms, so choose a service and storage that meet BC privacy requirements (PIPA) before switching them on.

## Photos

The photos are free Unsplash images loaded from images.unsplash.com. Photos of the actual store, counter and staff will look better and build more trust: replace the `src` of each `<img>` in `src/pages/` with files in `assets/`.

## Business details to confirm

Address, phone, fax and hours come from the pharmacy's public directory listing. Confirm them, along with the delivery area and the services offered, before launch.
