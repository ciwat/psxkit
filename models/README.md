# My models

Put your own `.glb`, `.stl`, `.obj` or `.ply` files here, or drag them onto the scene editor's window. They appear in the model list
under **My models** and go through the same low-poly converter as the scans.

- GLB is best: it keeps colours. Files with an outside texture (`.obj` with a `.mtl`) come in plain grey.
- Models from Sketchfab: choose the GLB download. Author and licence are read from the file.
- For any other model, put its credit in a text file with the same name, such as `my-heart.txt`: `Author, CC-BY, https://...`
- Many scans lie on their side. Change **Turn** to stand them up, usually -90 in the first box.

Git ignores everything in this folder except this file, so your models are not published by accident. **Built scenes are different:**
`max/psx_<name>.jxf` and `.png` contain a version of every model used. Check the licences before you share those.
