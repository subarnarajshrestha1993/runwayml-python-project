"""Optional CPU image model. Import heavy dependencies only when requested."""
MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"


def load_cpu_model():
    import torch
    from diffusers import StableDiffusionPipeline

    torch.set_num_threads(4)
    return StableDiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float32, use_safetensors=True
    ).to("cpu")


def generate_image(model, prompt, seed, steps=15):
    import torch
    if not prompt.strip():
        raise ValueError("Scene prompt is empty.")
    return model(
        prompt=prompt,
        width=512, height=512,
        num_inference_steps=steps,
        generator=torch.Generator(device="cpu").manual_seed(seed),
    ).images[0]
