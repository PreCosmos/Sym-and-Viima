"""Concept art for the models: every model is photographed from four sides, and the sheet is painted over.

    python art/make_concepts.py village/home items/cup       (all of them without a name)

Needs Blender, Pillow, scipy and a ComfyUI server of your own at 127.0.0.1:8188 (or COMFY=host:port) with
flux-2-klein-4b, qwen_3_4b_fp4_flux2 and flux2-vae. SEED=3 paints another version. Look at every sheet in
art/concept before `python tools/dev.py paint village/home` lays it on the model.
"""
import io
import json
import os
import subprocess
import sys
import time
import urllib.request
import uuid

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "art", "concept"), os.path.join(HERE, "tools")]
from designs import ALL  # noqa: E402
SERVER = "http://" + os.environ.get("COMFY", "127.0.0.1:8188")
WORDS = ("Image 1 is a model sheet of {}, shown from four sides. Repaint the whole sheet as lavish hand-painted anime film art, as in the most beloved "
         "animated fantasy films. Keep all four views exactly in place with exactly the same shapes, sizes and outlines, and fill every surface with rich "
         "painted detail and brushwork, warm and cool colour variation, crisp detail. Bright, warm, saturated, cheerful colours. Completely flat even light "
         "without light beams, no cast shadows, no writing, no letters, nothing added around the objects, plain grey background.")


def ask(path, data=None, kind="application/json"):
    with urllib.request.urlopen(urllib.request.Request(SERVER + path, data, {"Content-Type": kind} if data else {})) as r:
        return r.read()


def painted(sheet, words, wide, high, seed):
    mark = uuid.uuid4().hex
    body = f'--{mark}\r\nContent-Disposition: form-data; name="image"; filename="{mark}.png"\r\nContent-Type: image/png\r\n\r\n'.encode() + sheet + f"\r\n--{mark}--\r\n".encode()
    name = json.loads(ask("/upload/image", body, "multipart/form-data; boundary=" + mark))["name"]
    n = lambda kind, **inputs: {"class_type": kind, "inputs": inputs}
    graph = {
        "net": n("UNETLoader", unet_name="flux-2-klein-4b.safetensors", weight_dtype="default"), "vae": n("VAELoader", vae_name="flux2-vae.safetensors"),
        "clip": n("CLIPLoader", clip_name="qwen_3_4b_fp4_flux2.safetensors", type="flux2", device="default"), "text": n("CLIPTextEncode", clip=["clip", 0], text=words),
        "none": n("ConditioningZeroOut", conditioning=["text", 0]), "pic": n("LoadImage", image=name),
        "fit": n("ImageScaleToTotalPixels", image=["pic", 0], upscale_method="lanczos", megapixels=wide * high / 1048576, resolution_steps=16),
        "lat": n("VAEEncode", pixels=["fit", 0], vae=["vae", 0]), "yes": n("ReferenceLatent", conditioning=["text", 0], latent=["lat", 0]), "no": n("ReferenceLatent", conditioning=["none", 0], latent=["lat", 0]),
        "made": n("SamplerCustomAdvanced", noise=["seed", 0], guider=["guide", 0], sampler=["euler", 0], sigmas=["steps", 0], latent_image=["empty", 0]),
        "seed": n("RandomNoise", noise_seed=seed), "guide": n("CFGGuider", model=["net", 0], positive=["yes", 0], negative=["no", 0], cfg=1.0), "euler": n("KSamplerSelect", sampler_name="euler"),
        "steps": n("Flux2Scheduler", steps=4, width=wide, height=high), "empty": n("EmptyFlux2LatentImage", width=wide, height=high, batch_size=1),
        "out": n("VAEDecode", samples=["made", 0], vae=["vae", 0]), "save": n("SaveImage", images=["out", 0], filename_prefix="concept")}
    job = json.loads(ask("/prompt", json.dumps({"prompt": graph}).encode()))["prompt_id"]
    while job not in (past := json.loads(ask("/history/" + job))):
        time.sleep(1)
    if "save" not in past[job].get("outputs", {}):
        sys.exit("The painter gave up: " + json.dumps(past[job].get("status", {}))[:600])
    one = past[job]["outputs"]["save"]["images"][0]
    return ask(f"/view?filename={one['filename']}&subfolder={one['subfolder']}&type={one['type']}")


def main(names):
    from PIL import Image
    from dev import blender
    for name in names or ALL:
        cell = 1024 if name.startswith("village/") else 512
        raw = os.path.join(HERE, "art", ".cache", name.replace("/", "_") + ".png")
        os.makedirs(os.path.dirname(raw), exist_ok=True)
        subprocess.run([blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "art", "blender", "painting.py"), "--", "views",
                        os.path.join(HERE, "assets", "models", name + ".glb"), raw], check=True, env={**os.environ, "CELL": str(cell)}, stdout=subprocess.DEVNULL)
        a = Image.open(raw)
        flat = Image.new("RGB", a.size, (120, 124, 128))
        flat.paste(a, (0, 0), a)
        png = io.BytesIO()
        flat.save(png, "PNG")
        art = Image.open(io.BytesIO(painted(png.getvalue(), WORDS.format(ALL[name]), cell * 2, cell * 2, int(os.environ.get("SEED", 7))))).convert("RGB")
        spread(art, a).save(os.path.join(HERE, "assets", "models", name + "_paint.webp"), quality=90)
        art.save(os.path.join(HERE, "art", "concept", name + ".webp"), quality=88)
        print(name)


def spread(art, a):
    """The colours run on past the outline, so that no background shows at the edges."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    solid = ndimage.binary_erosion(np.asarray(a)[:, :, 3] > 200, iterations=2)
    i = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    return Image.fromarray(np.asarray(art)[i[0], i[1]])


if __name__ == "__main__":
    main(sys.argv[1:])
