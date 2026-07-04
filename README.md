# Unprivileged Package Generation Simulation

This example demonstrates the core concept of unprivileged packaging (fakeroot/pseudoroot). It shows how an unprivileged Python process can programmatically generate a tarball containing files owned by 'root' (UID/GID 0) without requiring actual root privileges or sudo on the host system.

## Language

`python`

## How to Run

Run 'python unprivileged_packager.py' in your terminal (Linux or macOS).

## Original Article

This example accompanies the Turkish article: [Yetkisiz Paketleme: Fakeroot, Pseudoroot ve Hakoniwa Nedir?](https://fatihsoysal.com/blog/yetkisiz-paketleme-fakeroot-pseudoroot-ve-hakoniwa-nedir/).

## License

MIT — see [LICENSE](LICENSE).
