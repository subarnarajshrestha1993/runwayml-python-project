"""Optional paid Runway SDK integration."""
def generate_clip(api_key, prompt, ratio, model="seedance2_5"):
    from runwayml import RunwayML
    if not api_key or not prompt.strip():
        raise ValueError("Enter your Runway API key and video prompt.")
    client = RunwayML(api_key=api_key)
    task = client.text_to_video.create(
        model=model, prompt_text=prompt, ratio=ratio, duration=5
    ).wait_for_task_output()
    if not task.output:
        raise RuntimeError("Runway returned no video URL.")
    return task.output[0]
