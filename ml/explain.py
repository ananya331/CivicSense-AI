"""Grad-CAM for one local binary classifier input. Return a heatmap in memory."""


def grad_cam(model, image, layer):
    import torch

    if image.ndim != 4 or image.shape[0] != 1 or model.training:
        raise ValueError("One image and evaluation mode required")
    activations = []
    hook = layer.register_forward_hook(
        lambda _layer, _args, output: activations.append(output)
    )
    try:
        with torch.enable_grad():
            score = model(image.detach().requires_grad_(True)).reshape(())
            (activation,) = activations
            (grad,) = torch.autograd.grad(score, activation)
            weights = grad.mean(dim=(2, 3), keepdim=True)
            heat = (activation * weights).sum(dim=1, keepdim=True).relu()
            heat = torch.nn.functional.interpolate(
                heat, size=image.shape[-2:], mode="bilinear", align_corners=False
            )
            return (heat / heat.max().clamp_min(1e-8))[0, 0].detach()
    finally:
        hook.remove()
