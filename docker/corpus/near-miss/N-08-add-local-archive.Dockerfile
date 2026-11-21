# corpus: NEAR-MISS (expected PASS) ADD of a local tar archive, which is what ADD is for; origin: authored for this corpus
FROM scratch

ADD rootfs.tar.xz /

USER 10001
CMD ["/bin/app"]
