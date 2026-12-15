SAGRES — 17 Years of Silence | PrompTugal.news
Extract the entire folder. Open index.html in your browser. Guide.md contains the editable text.
images/ includes every available production JPEG. diagrams/ contains nine SVGs and eight Graphviz sources.
source/ contains the original Python, C++, shell and subtitle files. The extensionless detail file is a Python fragment.
assets/ contains precomputed meshes (mesh, galo, ptmesh), RGBA textures (door, fish) and the RGB screen bank (screens).
The movie, raw frame caches, binaries and WAV intermediates are omitted. The guide is an edited technical edition with actual code excerpts.

Optional rebuild on Linux
Use bash rebuild.sh from the extracted folder with 12 GiB or more free. It creates a fresh render directory.
Requires Python 3, Pillow, NumPy, SciPy, GCC with OpenMP, FFmpeg with flite including awb, libx264, AAC and mov_text, FFprobe and DejaVu Sans fonts under /usr/share/fonts/truetype/dejavu/.
To regenerate meshes and textures, use REMODEL=1 bash rebuild.sh. This also requires Blender 4.3.2 and Caveat_700Bold.ttf under /usr/share/fonts/truetype/artifacts/caveat/ or adapted paths in the scripts.
The rebuild wrapper was assembled after production and syntax checked. It was not run end to end. Use the final source versions directly. The historical patch scripts are reference material.
The raw assets are highly compressible. This folder uses about 220 MiB after extraction.
