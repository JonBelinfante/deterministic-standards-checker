# Building the site

The site is built with make. The Makefile at the top of the repository
has three targets:

```make
.PHONY: build serve clean

build:
	mkdir -p public
	cp -r static/. public/
	python3 render.py --out public

serve: build
	python3 -m http.server --directory public 8000

clean:
	rm -rf public
```

Make needs a tab, not spaces, at the start of each recipe line, so keep
the tabs when you copy these targets into your own Makefile.

## Common targets

- `make build` writes the site to the `public` folder.
- `make serve` builds the site and serves it on port 8000.
- `make clean` deletes the `public` folder.
