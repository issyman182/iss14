using Content.Client.Resources;
using Content.Client.Stylesheets;
using Robust.Client.UserInterface;
using Robust.Client.UserInterface.Controls;
using static Content.Client.Stylesheets.StylesheetHelpers;

namespace Content.Client._Shitmed.Stylesheets;

/// <summary>
///     Hover textures for the body part buttons of the targeting doll.
///     iss14: these rules lived in StyleNano until upstream removed it.
/// </summary>
[CommonSheetlet]
public sealed class TargetDollSheetlet : Sheetlet<PalettedStylesheet>
{
    private const string DollPath = "/Textures/_Shitmed/Interface/Targeting/Doll/";

    private static readonly (string StyleClass, string Texture)[] Buttons =
    [
        ("TargetDollButtonHead", "head_hover"),
        ("TargetDollButtonChest", "torso_hover"),
        ("TargetDollButtonGroin", "groin_hover"),
        ("TargetDollButtonLeftArm", "leftarm_hover"),
        ("TargetDollButtonLeftHand", "lefthand_hover"),
        ("TargetDollButtonRightArm", "rightarm_hover"),
        ("TargetDollButtonRightHand", "righthand_hover"),
        ("TargetDollButtonLeftLeg", "leftleg_hover"),
        ("TargetDollButtonLeftFoot", "leftfoot_hover"),
        ("TargetDollButtonRightLeg", "rightleg_hover"),
        ("TargetDollButtonRightFoot", "rightfoot_hover"),
        ("TargetDollButtonEyes", "eyes_hover"),
        ("TargetDollButtonMouth", "mouth_hover"),
    ];

    public override StyleRule[] GetRules(PalettedStylesheet sheet, object config)
    {
        var rules = new StyleRule[Buttons.Length];

        for (var i = 0; i < Buttons.Length; i++)
        {
            var (styleClass, texture) = Buttons[i];
            rules[i] = E<TextureButton>()
                .Class(styleClass)
                .PseudoHovered()
                .Prop(TextureButton.StylePropertyTexture, ResCache.GetTexture($"{DollPath}{texture}.png"));
        }

        return rules;
    }
}
