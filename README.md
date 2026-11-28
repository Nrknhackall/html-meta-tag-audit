# HTML Meta Tag Audit

Inspect only a local document's `<head>` for its title, meta tags, links, duplicates, and missing recommended metadata (`title`, `description`, `viewport`, and canonical link). It never fetches remote URLs or modifies files.

```powershell
python html_meta_tag_audit.py page.html
```

This is a lightweight inventory, not a full SEO or HTML conformance checker. Requires Python 3.10+; standard library only.

Run tests with `python -m unittest discover -s tests -v`.
