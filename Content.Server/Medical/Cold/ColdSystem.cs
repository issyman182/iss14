using System.Linq;
using Content.Server.Chat.Systems;
using Content.Server.StationEvents.Events;
using Content.Shared.Damage;
using Content.Shared.Damage.Prototypes;
using Content.Shared.Damage.Systems;
using Content.Shared.GameTicking.Components;
using Content.Shared.GameTicking.Rules;
using Content.Shared.Humanoid;
using Content.Shared.Mobs.Systems;
using Robust.Server.Player;
using Robust.Shared.GameObjects;
using Robust.Shared.Enums;
using Robust.Shared.Player;
using Robust.Shared.Prototypes;
using Robust.Shared.Random;
using Robust.Shared.Timing;

namespace Content.Server.Medical.Cold;

/// <summary>
/// Runs the Cold infection: periodic damage, coughing after damage, and proximity spread.
/// </summary>
public sealed partial class ColdSystem : EntitySystem
{
    private static readonly ProtoId<DamageTypePrototype> PoisonDamage = "Poison";

    [Dependency] private IGameTiming _timing = default!;
    [Dependency] private MobStateSystem _mobState = default!;
    [Dependency] private EntityLookupSystem _lookup = default!;
    [Dependency] private DamageableSystem _damageable = default!;
    [Dependency] private ChatSystem _chat = default!;

    private readonly HashSet<EntityUid> _nearbyPlayers = new();

    public override void Update(float frameTime)
    {
        base.Update(frameTime);

        var now = _timing.CurTime;
        var query = EntityQueryEnumerator<ColdInfectionComponent, TransformComponent>();
        while (query.MoveNext(out var uid, out var infection, out var transform))
        {
            if (now >= infection.EndTime)
            {
                RemCompDeferred<ColdInfectionComponent>(uid);
                continue;
            }

            if (now >= infection.NextDamageTime)
            {
                _damageable.TryChangeDamage(uid,
                    new DamageSpecifier(ProtoMan.Index(PoisonDamage), 0.3f),
                    interruptsDoAfters: false);
                infection.NextDamageTime = now + TimeSpan.FromMinutes(1);

                // Cough with the cold's own damage only, not with every hit the carrier takes.
                // The emote system supplies the appropriate voice sound for the entity.
                _chat.TryEmoteWithChat(uid, "Cough");
            }

            if (now < infection.NextSpreadTime)
                continue;

            infection.NextSpreadTime = now + TimeSpan.FromSeconds(5);
            _lookup.GetEntitiesInRange(transform.Coordinates, 2f, _nearbyPlayers);

            foreach (var candidate in _nearbyPlayers)
            {
                if (candidate == uid || !CanCatchCold(candidate) || HasComp<ColdInfectionComponent>(candidate))
                    continue;

                Infect(candidate);
            }
        }
    }

    /// <summary>
    /// Applies a cold for twenty minutes, unless the target already has one.
    /// </summary>
    public void Infect(EntityUid uid)
    {
        if (!CanCatchCold(uid) || HasComp<ColdInfectionComponent>(uid))
            return;

        var now = _timing.CurTime;
        AddComp(uid, new ColdInfectionComponent
        {
            NextDamageTime = now + TimeSpan.FromMinutes(1),
            NextSpreadTime = now + TimeSpan.FromSeconds(5),
            EndTime = now + TimeSpan.FromMinutes(20)
        });
    }

    /// <summary>
    /// Only a living crew character that a player is controlling can catch a cold.
    /// Ghosts, cyborgs, the station AI and animals have no humanoid body and are left out.
    /// </summary>
    public bool CanCatchCold(EntityUid uid)
    {
        return HasComp<ActorComponent>(uid)
               && HasComp<HumanoidAppearanceComponent>(uid)
               && !_mobState.IsDead(uid);
    }
}

/// <summary>
/// Starts a cold on one random in-game player when the Cold station event fires.
/// </summary>
public sealed partial class ColdRuleSystem : StationEventSystem<ColdRuleComponent>
{
    [Dependency] private IPlayerManager _players = default!;
    [Dependency] private IRobustRandom _random = default!;
    [Dependency] private ColdSystem _cold = default!;

    protected override void Started(Entity<ColdRuleComponent, GameRuleComponent> ent, ref GameRuleStartedEvent args)
    {
        base.Started(ent, ref args);

        var players = _players.Sessions
            .Where(session => session.Status == SessionStatus.InGame && session.AttachedEntity is { } entity && _cold.CanCatchCold(entity))
            .Select(session => session.AttachedEntity!.Value)
            .ToList();

        if (players.Count > 0)
            _cold.Infect(_random.Pick(players));
    }
}
