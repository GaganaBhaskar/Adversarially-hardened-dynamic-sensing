
import torch
import torch.nn as nn
import torch.nn.functional as F

from torchvision.models import mobilenet_v3_small


class ConvNormAct(nn.Sequential):

    def __init__(self, in_channels, out_channels):

        super().__init__(
            nn.Conv2d(
                in_channels,
                out_channels,
                kernel_size=1,
                bias=False
            ),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )


class DepthwiseRefinement(nn.Sequential):

    def __init__(self, in_channels, out_channels):

        super().__init__(
            nn.Conv2d(
                in_channels,
                in_channels,
                kernel_size=3,
                padding=1,
                groups=in_channels,
                bias=False
            ),
            nn.BatchNorm2d(in_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(
                in_channels,
                out_channels,
                kernel_size=1,
                bias=False
            ),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )


class SensorAwareMobileNetV3Small(nn.Module):

    def __init__(
        self,
        num_classes=4,
        pretrained_state=None
    ):

        super().__init__()

        backbone = mobilenet_v3_small(
            weights=None
        )

        if pretrained_state is not None:

            backbone.load_state_dict(
                pretrained_state,
                strict=True
            )

        self.encoder = backbone.features

        # Replace the original RGB convolution with
        # a four-channel sensor-aware convolution.

        original = self.encoder[0][0]

        adapted = nn.Conv2d(
            in_channels=4,
            out_channels=original.out_channels,
            kernel_size=original.kernel_size,
            stride=original.stride,
            padding=original.padding,
            dilation=original.dilation,
            groups=original.groups,
            bias=original.bias is not None
        )

        with torch.no_grad():

            adapted.weight[:, :3].copy_(
                original.weight
            )

            # Preserve pretrained RGB behavior at
            # initialization. The mask weights are
            # learned during subsequent fine-tuning.

            adapted.weight[:, 3:].zero_()

            if original.bias is not None:

                adapted.bias.copy_(original.bias)

        self.encoder[0][0] = adapted

        # Fixed global input conditioning.
        # No per-image brightness normalization.
        # No access to the original scene radiance.

        self.register_buffer(
            "rgb_mean",
            torch.tensor(
                [0.485, 0.456, 0.406]
            ).view(1, 3, 1, 1)
        )

        self.register_buffer(
            "rgb_std",
            torch.tensor(
                [0.229, 0.224, 0.225]
            ).view(1, 3, 1, 1)
        )

        # MobileNetV3-Small feature taps:
        # 1/4 resolution: 16 channels
        # 1/8 resolution: 24 channels
        # 1/16 resolution: 48 channels
        # 1/32 resolution: 576 channels

        self.tap_indices = (1, 3, 8, 12)

        self.projections = nn.ModuleList([
            ConvNormAct(16, 32),
            ConvNormAct(24, 32),
            ConvNormAct(48, 32),
            ConvNormAct(576, 32)
        ])

        self.fusion = nn.Sequential(
            ConvNormAct(128, 64),
            DepthwiseRefinement(64, 32),
            DepthwiseRefinement(32, 32)
        )

        self.classifier = nn.Conv2d(
            32,
            num_classes,
            kernel_size=1
        )

    def condition_input(self, x):

        if x.ndim != 4 or x.shape[1] != 4:

            raise ValueError(
                "Expected [N, 4, H, W] sensor observations."
            )

        rgb = x[:, :3]
        sampling_mask = x[:, 3:4]

        # Fixed affine normalization for the
        # pretrained feature extractor.

        rgb = (
            rgb - self.rgb_mean
        ) / self.rgb_std

        return torch.cat(
            [rgb, sampling_mask],
            dim=1
        )

    def extract_features(self, x):

        x = self.condition_input(x)

        features = []

        for index, layer in enumerate(self.encoder):

            x = layer(x)

            if index in self.tap_indices:

                features.append(x)

        return features

    def forward(self, x):

        output_size = x.shape[-2:]

        features = self.extract_features(x)

        fusion_size = features[0].shape[-2:]

        projected = []

        for feature, projection in zip(
            features,
            self.projections
        ):

            feature = projection(feature)

            if feature.shape[-2:] != fusion_size:

                feature = F.interpolate(
                    feature,
                    size=fusion_size,
                    mode="bilinear",
                    align_corners=False
                )

            projected.append(feature)

        fused = torch.cat(
            projected,
            dim=1
        )

        fused = self.fusion(fused)

        logits = self.classifier(fused)

        return F.interpolate(
            logits,
            size=output_size,
            mode="bilinear",
            align_corners=False
        )
