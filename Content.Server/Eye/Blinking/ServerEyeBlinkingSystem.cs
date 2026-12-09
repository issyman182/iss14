using Content.Shared.Body;
using Content.Shared.Chat;
using Content.Shared.Eye.Blinking;

namespace Content.Server.Eye.Blinking;

/// <inheritdoc/>
public sealed partial class ServerEyeBlinkingSystem : EyeBlinkingSystem
{
    // TODO: Move all this stuff into Shared once chat is predicted.
    [SubscribeLocalEvent]
    private void OnEmote(Entity<EyeBlinkingComponent> ent, ref EmoteEvent args)
    {
        if (args.Handled)
            return;

        args.Handled = TrySendEmoteMessage(ent, args.Emote.ID);
    }

    private bool TrySendEmoteMessage(Entity<EyeBlinkingComponent> ent, string emoteId)
    {
        if (!ent.Comp.BlinkEmoteId.Contains(emoteId))
            return false;

        if (ent.Comp.Status != BlinkStatus.Normal)
            return false;

        var ev = new BlinkEyeEvent(GetNetEntity(ent.Owner));
        RaiseNetworkEvent(ev);
        return true;
    }
}
