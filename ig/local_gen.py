"""Free photoreal pictures on the GitHub runner's CPU with an open model (no API key).
  python ig/local_gen.py ig/shots-real.json   -> ig/out/<id>.jpg
"""
import json, os, sys, time
import torch
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler, AutoencoderKL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
MODEL = os.environ.get("LOCAL_MODEL", "SG161222/Realistic_Vision_V5.1_noVAE")
STEPS = int(os.environ.get("LOCAL_STEPS", "22"))
W, H = 640, 704  # near-square: tall frames made the model draw the person twice
REAL = ("RAW photo, photorealistic, detailed skin texture, natural light, sharp focus on the face")
NEG = ("cartoon, anime, painting, illustration, 3d render, cgi, deformed face, extra fingers, bad hands, "
       "blurry, lowres, text, watermark, logo, duplicate person, plastic skin, "
       "cleavage, crop top, bare midriff, navel, low neckline")


def log(line):
    print(line, flush=True)
    with open(os.path.join(OUT, "report.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


torch.set_num_threads(os.cpu_count() or 4)
log(f"loading {MODEL}")
vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe = StableDiffusionPipeline.from_pretrained(MODEL, vae=vae, torch_dtype=torch.float32, safety_checker=None)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="dpmsolver++", solver_type="midpoint",
                                                         use_karras_sigmas=True, final_sigmas_type="sigma_min")
pipe.set_progress_bar_config(disable=True)
pipe.enable_attention_slicing()

for n, s in enumerate(json.load(open(sys.argv[1], encoding="utf-8"))):
    t = time.time()
    g = torch.Generator().manual_seed(s.get("seed", 1000 + n))
    img = pipe(prompt=f"{s['prompt']} {REAL}", negative_prompt=NEG + ", " + s.get("neg", ""), width=s.get('w', W), height=s.get('h', H),
               num_inference_steps=STEPS, guidance_scale=5.5, generator=g).images[0]
    img.save(os.path.join(OUT, f"{s['id']}.jpg"), quality=94)
    log(f"{s['id']}: OK {time.time() - t:.0f}s")
