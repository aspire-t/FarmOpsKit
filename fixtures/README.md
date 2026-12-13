# Fixtures

Each directory holds one recorded screen:

- `screen.xml` — uiautomator XML hierarchy (committed)
- `screen.png` — screenshot (gitignored, may contain personal data)
- `meta.json` — capture metadata (optional for replay)

Record a new one with:

```bash
python3 scripts/record_fixture.py --name farm_list
```

Navigate to the target page by hand first. The recorder never taps or swipes.
