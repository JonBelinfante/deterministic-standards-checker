# imgshrink

imgshrink makes JPEG and PNG images smaller without changing how they
look.

## Usage

```bash
imgshrink photo.jpg
```

The smaller image is written next to the original, with `.small` before
its extension.

## Options

- `--quality`: the JPEG quality, from 1 to 100. The default is 85.
- `--keep-metadata`: keep the camera details in the image.

## Usage

Shrink every image in a folder:

```bash
imgshrink photos/
```
